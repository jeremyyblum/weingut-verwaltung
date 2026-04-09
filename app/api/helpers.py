from datetime import date, datetime

from flask import jsonify, request
from sqlalchemy import Date, Float, Integer, func

from app.extensions import db
from app.models import Kunde, Lager, Region

BESTELL_STATUS = ["offen", "in bearbeitung", "abgeschlossen", "storniert"]
LIEFER_STATUS = ["vorbereitet", "versendet", "zugestellt", "retourniert"]


class ApiError(Exception):
    def __init__(self, message: str, status_code: int = 400, *, code: str | None = None, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code
        self.details = details


def serialize(obj) -> dict:
    data = obj.as_dict()
    for key, value in data.items():
        if isinstance(value, (date, datetime)):
            data[key] = value.isoformat()
    return data


def json_error(message: str, status_code: int, *, code: str | None = None, details: dict | None = None):
    payload = {"error": message}
    if code:
        payload["code"] = code
    if details:
        payload["details"] = details
    return jsonify(payload), status_code


def format_ort(stadt, land):
    teile = [str(teil).strip() for teil in [stadt, land] if teil and str(teil).strip()]
    return ", ".join(teile) if teile else None


def format_adresse(strasse, plz, stadt, land):
    ort_teil = " ".join([str(teil).strip() for teil in [plz, stadt] if teil and str(teil).strip()])
    ort = ", ".join([str(teil).strip() for teil in [ort_teil, land] if teil and str(teil).strip()])
    teile = [str(teil).strip() for teil in [strasse, ort] if teil and str(teil).strip()]
    return ", ".join(teile) if teile else None


def normalize_status(value: str) -> str:
    return str(value).strip().lower().replace("_", " ")


def normalize_bestellstatus(value: str) -> str:
    normalized = normalize_status(value)
    if normalized == "geschlossen":
        return "abgeschlossen"
    return normalized


def validate_status(value: str, allowed: list[str], field_name: str) -> str:
    normalized = normalize_status(value)
    if normalized not in allowed:
        raise ValueError(f"UngÃ¼ltiger {field_name}. Erlaubt: {', '.join(allowed)}")
    return normalized


def bestellstatus_from_lieferstatus(lieferstatus: str) -> str:
    normalized = validate_status(lieferstatus, LIEFER_STATUS, "Lieferstatus")
    mapping = {
        "vorbereitet": "in bearbeitung",
        "versendet": "in bearbeitung",
        "zugestellt": "abgeschlossen",
        "retourniert": "in bearbeitung",
    }
    return mapping[normalized]


def resolve_lager_id_for_lieferung(payload: dict):
    if payload.get("lager_id") not in (None, ""):
        return int(payload["lager_id"])

    if not bool(payload.get("create_lager", False)):
        raise ValueError("Bitte Lager auswÃ¤hlen oder neues Lager anlegen")

    lager_payload = payload.get("lager") or {}
    required = ["name", "strasse", "plz", "stadt", "land"]
    missing = [field for field in required if not str(lager_payload.get(field, "")).strip()]
    if missing:
        raise ValueError(f"Fehlende Lagerfelder: {', '.join(missing)}")

    existing = (
        db.session.query(Lager)
        .filter(
            func.lower(Lager.name) == str(lager_payload["name"]).strip().lower(),
            func.lower(Lager.stadt) == str(lager_payload["stadt"]).strip().lower(),
        )
        .first()
    )
    if existing is not None:
        return int(existing.id)

    lager = Lager(
        name=str(lager_payload["name"]).strip(),
        strasse=str(lager_payload["strasse"]).strip(),
        plz=str(lager_payload["plz"]).strip(),
        stadt=str(lager_payload["stadt"]).strip(),
        land=str(lager_payload["land"]).strip(),
    )
    db.session.add(lager)
    db.session.flush()
    return int(lager.id)


def resolve_kunde_id(payload: dict):
    if payload.get("kunde_id") not in (None, ""):
        return int(payload["kunde_id"])

    if not bool(payload.get("create_kunde", False)):
        raise ValueError("Bitte Kunde auswÃ¤hlen oder neuen Kunden anlegen")

    kunde_payload = payload.get("kunde") or {}
    required = ["vorname", "nachname", "email", "strasse", "plz", "stadt", "land"]
    missing = [field for field in required if not str(kunde_payload.get(field, "")).strip()]
    if missing:
        raise ValueError(f"Fehlende Kundenfelder: {', '.join(missing)}")

    kunde_seit_raw = str(kunde_payload.get("kunde_seit", "")).strip()
    kunde_seit = date.fromisoformat(kunde_seit_raw) if kunde_seit_raw else date.today()

    kunde = Kunde(
        vorname=str(kunde_payload["vorname"]).strip(),
        nachname=str(kunde_payload["nachname"]).strip(),
        email=str(kunde_payload["email"]).strip(),
        telefonnummer=str(kunde_payload.get("telefonnummer", "")).strip() or None,
        kunde_seit=kunde_seit,
        strasse=str(kunde_payload["strasse"]).strip(),
        plz=str(kunde_payload["plz"]).strip(),
        stadt=str(kunde_payload["stadt"]).strip(),
        land=str(kunde_payload["land"]).strip(),
    )
    db.session.add(kunde)
    db.session.flush()
    return int(kunde.id)


def resolve_region_id(payload: dict):
    if payload.get("region_id") not in (None, ""):
        return int(payload["region_id"])

    region_name = str(payload.get("region_name", "")).strip()
    if not region_name:
        if bool(payload.get("create_region_if_missing", False)):
            raise ValueError("Bitte Regionname fÃ¼r die neue Region eingeben")
        raise ValueError("Bitte Region auswÃ¤hlen")

    region_land = str(payload.get("region_land", "")).strip()

    if region_land:
        region = (
            db.session.query(Region)
            .filter(
                func.lower(Region.name) == region_name.lower(),
                func.lower(Region.land) == region_land.lower(),
            )
            .first()
        )
    else:
        region = db.session.query(Region).filter(func.lower(Region.name) == region_name.lower()).first()

    if region is None:
        allow_create = bool(payload.get("create_region_if_missing", False))
        if not allow_create:
            raise ValueError(
                f"Region '{region_name}' wurde nicht gefunden. Aktiviere 'Neue Region anlegen' oder wÃ¤hle eine bestehende Region."
            )
        if not region_land:
            raise ValueError("FÃ¼r eine neue Region ist das Feld 'Region Land' erforderlich")

        region = Region(
            name=region_name,
            land=region_land,
            subregion=str(payload.get("region_subregion", "")).strip() or None,
            beschreibung=str(payload.get("region_beschreibung", "")).strip() or None,
        )
        db.session.add(region)
        db.session.flush()

    return int(region.id)


def resolve_lager_id(payload: dict):
    if payload.get("lager_id") not in (None, ""):
        return int(payload["lager_id"])

    lager_name = str(payload.get("lager_name", "")).strip()
    if not lager_name:
        raise ValueError("Bitte Lager auswÃ¤hlen")

    lager = db.session.query(Lager).filter(func.lower(Lager.name) == lager_name.lower()).first()
    if lager is None:
        raise ValueError(f"Lager '{lager_name}' wurde nicht gefunden")

    return int(lager.id)


def allowed_fields(model, include_id: bool = False) -> set[str]:
    fields = {column.name for column in model.__table__.columns}
    if not include_id:
        fields.discard("id")
    return fields


def coerce_payload(model, payload: dict) -> dict:
    columns = {column.name: column for column in model.__table__.columns}
    coerced = {}

    for key, value in payload.items():
        column = columns[key]

        if value == "":
            coerced[key] = None
            continue

        if isinstance(column.type, Date) and isinstance(value, str):
            coerced[key] = date.fromisoformat(value)
            continue

        if isinstance(column.type, Integer):
            coerced[key] = int(value)
            continue

        if isinstance(column.type, Float):
            coerced[key] = float(value)
            continue

        coerced[key] = value

    return coerced


def coerce_query_value(column, value: str):
    if isinstance(column.type, Date):
        return date.fromisoformat(value)
    if isinstance(column.type, Integer):
        return int(value)
    if isinstance(column.type, Float):
        return float(value)
    return value


def apply_query_options(query, model):
    columns = {column.name: column for column in model.__table__.columns}

    for key, value in request.args.items():
        if key in {"sort", "limit", "offset"}:
            continue

        if key.endswith("_min"):
            field_name = key[:-4]
            column = columns.get(field_name)
            if column is None:
                continue
            query = query.filter(column >= coerce_query_value(column, value))
            continue

        if key.endswith("_max"):
            field_name = key[:-4]
            column = columns.get(field_name)
            if column is None:
                continue
            query = query.filter(column <= coerce_query_value(column, value))
            continue

        column = columns.get(key)
        if column is None:
            continue
        query = query.filter(column == coerce_query_value(column, value))

    sort_field = request.args.get("sort")
    if sort_field:
        descending = sort_field.startswith("-")
        field_name = sort_field[1:] if descending else sort_field
        column = columns.get(field_name)
        if column is not None:
            query = query.order_by(column.desc() if descending else column.asc())

    limit_value = request.args.get("limit")
    if limit_value:
        query = query.limit(min(max(int(limit_value), 1), 500))

    offset_value = request.args.get("offset")
    if offset_value:
        query = query.offset(max(int(offset_value), 0))

    return query

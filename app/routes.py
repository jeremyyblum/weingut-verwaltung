from datetime import date, datetime

from flask import Blueprint, jsonify, request
from sqlalchemy import Date, Float, Integer, and_, func
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Bestellung, Kunde, Lager, Lagerbestand, Lieferung, OrderItem, Region, Wein

api_bp = Blueprint("api", __name__)

BESTELL_STATUS = ["offen", "in bearbeitung", "abgeschlossen", "storniert"]
LIEFER_STATUS = ["vorbereitet", "versendet", "zugestellt", "retourniert"]

ENTITY_MAP = {
    "weine": Wein,
    "regionen": Region,
    "kunden": Kunde,
    "lager": Lager,
    "lagerbestaende": Lagerbestand,
    "bestellungen": Bestellung,
    "order_items": OrderItem,
    "lieferungen": Lieferung,
}


@api_bp.route("/<path:_any>", methods=["OPTIONS"])
def options_handler(_any: str):
    return "", 204


def _serialize(obj) -> dict:
    data = obj.as_dict()
    for key, value in data.items():
        if isinstance(value, (date, datetime)):
            data[key] = value.isoformat()
    return data


def _json_error(message: str, status_code: int):
    return jsonify({"error": message}), status_code


def _format_ort(stadt, land):
    teile = [str(teil).strip() for teil in [stadt, land] if teil and str(teil).strip()]
    return ", ".join(teile) if teile else None


def _format_adresse(strasse, plz, stadt, land):
    ort_teil = " ".join([str(teil).strip() for teil in [plz, stadt] if teil and str(teil).strip()])
    ort = ", ".join([str(teil).strip() for teil in [ort_teil, land] if teil and str(teil).strip()])
    teile = [str(teil).strip() for teil in [strasse, ort] if teil and str(teil).strip()]
    return ", ".join(teile) if teile else None


def _normalize_status(value: str) -> str:
    return str(value).strip().lower().replace("_", " ")


def _normalize_bestellstatus(value: str) -> str:
    normalized = _normalize_status(value)
    if normalized == "geschlossen":
        return "abgeschlossen"
    return normalized


def _validate_status(value: str, allowed: list[str], field_name: str) -> str:
    normalized = _normalize_status(value)
    if normalized not in allowed:
        raise ValueError(f"Ungültiger {field_name}. Erlaubt: {', '.join(allowed)}")
    return normalized


def _bestellstatus_from_lieferstatus(lieferstatus: str) -> str:
    normalized = _validate_status(lieferstatus, LIEFER_STATUS, "Lieferstatus")
    mapping = {
        "vorbereitet": "in bearbeitung",
        "versendet": "in bearbeitung",
        "zugestellt": "abgeschlossen",
        "retourniert": "in bearbeitung",
    }
    return mapping[normalized]


def _resolve_lager_id_for_lieferung(payload: dict):
    if payload.get("lager_id") not in (None, ""):
        return int(payload["lager_id"])

    if not bool(payload.get("create_lager", False)):
        raise ValueError("Bitte Lager auswählen oder neues Lager anlegen")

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


def _resolve_kunde_id(payload: dict):
    if payload.get("kunde_id") not in (None, ""):
        return int(payload["kunde_id"])

    if not bool(payload.get("create_kunde", False)):
        raise ValueError("Bitte Kunde auswählen oder neuen Kunden anlegen")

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


def _resolve_region_id(payload: dict):
    if payload.get("region_id") not in (None, ""):
        return int(payload["region_id"])

    region_name = str(payload.get("region_name", "")).strip()
    if not region_name:
        if bool(payload.get("create_region_if_missing", False)):
            raise ValueError("Bitte Regionname für die neue Region eingeben")
        raise ValueError("Bitte Region auswählen")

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
                f"Region '{region_name}' wurde nicht gefunden. Aktiviere 'Neue Region anlegen' oder wähle eine bestehende Region."
            )

        if not region_land:
            raise ValueError("Für eine neue Region ist das Feld 'Region Land' erforderlich")

        region = Region(
            name=region_name,
            land=region_land,
            subregion=str(payload.get("region_subregion", "")).strip() or None,
            beschreibung=str(payload.get("region_beschreibung", "")).strip() or None,
        )
        db.session.add(region)
        db.session.flush()

    return int(region.id)


def _resolve_lager_id(payload: dict):
    if payload.get("lager_id") not in (None, ""):
        return int(payload["lager_id"])

    lager_name = str(payload.get("lager_name", "")).strip()
    if not lager_name:
        raise ValueError("Bitte Lager auswählen")

    lager = db.session.query(Lager).filter(func.lower(Lager.name) == lager_name.lower()).first()
    if lager is None:
        raise ValueError(f"Lager '{lager_name}' wurde nicht gefunden")

    return int(lager.id)


def _get_model_or_none(entity: str):
    return ENTITY_MAP.get(entity)


def _allowed_fields(model, include_id: bool = False) -> set[str]:
    fields = {column.name for column in model.__table__.columns}
    if not include_id:
        fields.discard("id")
    return fields


def _coerce_payload(model, payload: dict) -> dict:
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


def _coerce_query_value(column, value: str):
    if isinstance(column.type, Date):
        return date.fromisoformat(value)
    if isinstance(column.type, Integer):
        return int(value)
    if isinstance(column.type, Float):
        return float(value)
    return value


def _apply_query_options(query, model):
    columns = {column.name: column for column in model.__table__.columns}

    for key, value in request.args.items():
        if key in {"sort", "limit", "offset"}:
            continue

        if key.endswith("_min"):
            field_name = key[:-4]
            column = columns.get(field_name)
            if column is None:
                continue
            query = query.filter(column >= _coerce_query_value(column, value))
            continue

        if key.endswith("_max"):
            field_name = key[:-4]
            column = columns.get(field_name)
            if column is None:
                continue
            query = query.filter(column <= _coerce_query_value(column, value))
            continue

        column = columns.get(key)
        if column is None:
            continue
        query = query.filter(column == _coerce_query_value(column, value))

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


@api_bp.get("/<entity>")
def list_entities(entity: str):
    model = _get_model_or_none(entity)
    if model is None:
        return _json_error("Unbekannte Entität", 404)

    query = db.session.query(model)
    query = _apply_query_options(query, model)
    rows = query.all()
    return jsonify([_serialize(row) for row in rows])


@api_bp.get("/<entity>/<int:row_id>")
def get_entity(entity: str, row_id: int):
    model = _get_model_or_none(entity)
    if model is None:
        return _json_error("Unbekannte Entität", 404)

    row = db.session.get(model, row_id)
    if row is None:
        return _json_error("Datensatz nicht gefunden", 404)

    return jsonify(_serialize(row))


@api_bp.post("/<entity>")
def create_entity(entity: str):
    model = _get_model_or_none(entity)
    if model is None:
        return _json_error("Unbekannte Entität", 404)

    payload = request.get_json(silent=True) or {}
    allowed_fields = _allowed_fields(model)
    unknown_fields = set(payload.keys()) - allowed_fields
    if unknown_fields:
        return _json_error(f"Unbekannte Felder: {', '.join(sorted(unknown_fields))}", 400)

    payload = _coerce_payload(model, payload)
    row = model(**payload)
    db.session.add(row)

    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        return _json_error(f"Integritätsfehler: {exc.orig}", 400)

    return jsonify(_serialize(row)), 201


@api_bp.put("/<entity>/<int:row_id>")
@api_bp.patch("/<entity>/<int:row_id>")
def update_entity(entity: str, row_id: int):
    model = _get_model_or_none(entity)
    if model is None:
        return _json_error("Unbekannte Entität", 404)

    row = db.session.get(model, row_id)
    if row is None:
        return _json_error("Datensatz nicht gefunden", 404)

    payload = request.get_json(silent=True) or {}
    allowed_fields = _allowed_fields(model)
    unknown_fields = set(payload.keys()) - allowed_fields
    if unknown_fields:
        return _json_error(f"Unbekannte Felder: {', '.join(sorted(unknown_fields))}", 400)

    payload = _coerce_payload(model, payload)

    for field_name, value in payload.items():
        setattr(row, field_name, value)

    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        return _json_error(f"Integritätsfehler: {exc.orig}", 400)

    return jsonify(_serialize(row))


@api_bp.delete("/<entity>/<int:row_id>")
def delete_entity(entity: str, row_id: int):
    model = _get_model_or_none(entity)
    if model is None:
        return _json_error("Unbekannte Entität", 404)

    row = db.session.get(model, row_id)
    if row is None:
        return _json_error("Datensatz nicht gefunden", 404)

    db.session.delete(row)
    db.session.commit()
    return "", 204


@api_bp.get("/meta/wein-form")
def meta_wein_form():
    regionen = db.session.query(Region.id, Region.name).order_by(Region.name.asc()).all()
    lager = db.session.query(Lager.id, Lager.name).order_by(Lager.name.asc()).all()

    return jsonify(
        {
            "regionen": [{"id": row.id, "name": row.name} for row in regionen],
            "lager": [{"id": row.id, "name": row.name} for row in lager],
        }
    )


@api_bp.get("/meta/bestellung-form")
def meta_bestellung_form():
    kunden = (
        db.session.query(
            Kunde.id,
            Kunde.vorname,
            Kunde.nachname,
            Kunde.strasse,
            Kunde.plz,
            Kunde.stadt,
            Kunde.land,
        )
        .order_by(Kunde.nachname.asc(), Kunde.vorname.asc())
        .all()
    )
    weine = db.session.query(Wein.id, Wein.name, Wein.rebsorte, Wein.preis).order_by(Wein.name.asc()).all()
    lager = db.session.query(Lager.id, Lager.name).order_by(Lager.name.asc()).all()

    return jsonify(
        {
            "kunden": [
                {
                    "id": row.id,
                    "name": " ".join([teil for teil in [row.vorname, row.nachname] if teil]).strip(),
                    "adresse": {
                        "strasse": row.strasse,
                        "plz": row.plz,
                        "stadt": row.stadt,
                        "land": row.land,
                    },
                }
                for row in kunden
            ],
            "weine": [
                {
                    "id": row.id,
                    "name": row.name,
                    "rebsorte": row.rebsorte,
                    "preis": float(row.preis),
                }
                for row in weine
            ],
            "lager": [{"id": row.id, "name": row.name} for row in lager],
            "bestell_status": BESTELL_STATUS,
            "liefer_status": LIEFER_STATUS,
        }
    )


@api_bp.get("/meta/lieferung-form")
def meta_lieferung_form():
    has_delivery_subquery = db.session.query(Lieferung.id).filter(Lieferung.bestellung_id == Bestellung.id).exists()

    bestellungen = (
        db.session.query(Bestellung.id, Bestellung.status, Bestellung.bestelldatum)
        .filter(Bestellung.status.in_(["offen", "in bearbeitung"]))
        .filter(~has_delivery_subquery)
        .order_by(Bestellung.id.desc())
        .all()
    )
    lager = db.session.query(Lager.id, Lager.name).order_by(Lager.name.asc()).all()

    return jsonify(
        {
            "bestellungen": [
                {
                    "id": row.id,
                    "label": f"#{row.id} ({row.status}, {row.bestelldatum.isoformat() if row.bestelldatum else '-'})",
                }
                for row in bestellungen
            ],
            "lager": [{"id": row.id, "name": row.name} for row in lager],
            "liefer_status": LIEFER_STATUS,
        }
    )


@api_bp.get("/views/weine-uebersicht")
def view_weine_uebersicht():
    gesamtbestand_subquery = (
        db.session.query(
            Lagerbestand.wein_id.label("wein_id"),
            func.sum(Lagerbestand.quantitaet).label("gesamtbestand_wein"),
        )
        .group_by(Lagerbestand.wein_id)
        .subquery()
    )

    rows = (
        db.session.query(
            Wein.id.label("wein_id"),
            Wein.name.label("wein_name"),
            Wein.rebsorte.label("rebsorte"),
            Region.name.label("region_name"),
            Lager.id.label("lager_id"),
            Lager.name.label("lager_name"),
            Lager.stadt.label("lager_stadt"),
            Lager.land.label("lager_land"),
            func.coalesce(Lagerbestand.quantitaet, 0).label("quantitaet_im_lager"),
            func.coalesce(gesamtbestand_subquery.c.gesamtbestand_wein, 0).label("gesamtbestand_wein"),
        )
        .outerjoin(Region, Region.id == Wein.region_id)
        .outerjoin(Lagerbestand, Lagerbestand.wein_id == Wein.id)
        .outerjoin(Lager, Lager.id == Lagerbestand.lager_id)
        .outerjoin(gesamtbestand_subquery, gesamtbestand_subquery.c.wein_id == Wein.id)
        .order_by(Wein.id.asc(), Lager.id.asc())
        .all()
    )

    return jsonify(
        [
            {
                "wein_id": row.wein_id,
                "wein_name": row.wein_name,
                "rebsorte": row.rebsorte,
                "region_name": row.region_name,
                "lager_id": row.lager_id,
                "lager_name": row.lager_name,
                "lager_ort": _format_ort(row.lager_stadt, row.lager_land) if row.lager_id is not None else None,
                "quantitaet_im_lager": int(row.quantitaet_im_lager or 0),
                "gesamtbestand_wein": int(row.gesamtbestand_wein or 0),
            }
            for row in rows
        ]
    )


@api_bp.get("/views/bestellungen-uebersicht")
def view_bestellungen_uebersicht():
    rows = (
        db.session.query(
            Bestellung.id.label("bestellung_id"),
            Bestellung.bestelldatum.label("bestelldatum"),
            Bestellung.status.label("bestellstatus"),
            Kunde.id.label("kunde_id"),
            Kunde.vorname.label("kunde_vorname"),
            Kunde.nachname.label("kunde_nachname"),
            Kunde.email.label("kunde_email"),
            Kunde.strasse.label("kunde_strasse"),
            Kunde.plz.label("kunde_plz"),
            Kunde.stadt.label("kunde_stadt"),
            Kunde.land.label("kunde_land"),
            Bestellung.strasse.label("liefer_strasse"),
            Bestellung.plz.label("liefer_plz"),
            Bestellung.stadt.label("liefer_stadt"),
            Bestellung.land.label("liefer_land"),
            Wein.id.label("wein_id"),
            Wein.name.label("wein_name"),
            OrderItem.quantitaet.label("menge"),
            OrderItem.stueckpreis.label("stueckpreis"),
            (OrderItem.quantitaet * OrderItem.stueckpreis).label("positionswert"),
        )
        .join(Kunde, Kunde.id == Bestellung.kunde_id)
        .join(OrderItem, OrderItem.bestellung_id == Bestellung.id)
        .join(Wein, Wein.id == OrderItem.wein_id)
        .order_by(Bestellung.id.asc(), OrderItem.id.asc())
        .all()
    )

    return jsonify(
        [
            {
                "bestellung_id": row.bestellung_id,
                "bestelldatum": row.bestelldatum.isoformat() if row.bestelldatum else None,
                "bestellstatus": _normalize_bestellstatus(row.bestellstatus),
                "kunde_id": row.kunde_id,
                "kunde_name": " ".join([teil for teil in [row.kunde_vorname, row.kunde_nachname] if teil]).strip() or None,
                "kunde_email": row.kunde_email,
                "kunde_adresse": _format_adresse(row.kunde_strasse, row.kunde_plz, row.kunde_stadt, row.kunde_land),
                "lieferadresse": _format_adresse(row.liefer_strasse, row.liefer_plz, row.liefer_stadt, row.liefer_land),
                "wein_id": row.wein_id,
                "wein_name": row.wein_name,
                "menge": int(row.menge or 0),
                "stueckpreis": float(row.stueckpreis or 0),
                "positionswert": float(row.positionswert or 0),
            }
            for row in rows
        ]
    )


@api_bp.get("/views/lieferungen-uebersicht")
def view_lieferungen_uebersicht():
    rows = (
        db.session.query(
            Lieferung.id.label("lieferung_id"),
            Lieferung.status.label("lieferstatus"),
            Lieferung.versanddatum.label("versanddatum"),
            Bestellung.id.label("bestellung_id"),
            Bestellung.status.label("bestellstatus"),
            Bestellung.strasse.label("ziel_strasse"),
            Bestellung.plz.label("ziel_plz"),
            Bestellung.stadt.label("ziel_stadt"),
            Bestellung.land.label("ziel_land"),
            Lager.id.label("lager_id"),
            Lager.name.label("lager_name"),
            Lager.stadt.label("lager_stadt"),
            Lager.land.label("lager_land"),
        )
        .join(Bestellung, Bestellung.id == Lieferung.bestellung_id)
        .join(Lager, Lager.id == Lieferung.lager_id)
        .order_by(Lieferung.id.asc())
        .all()
    )

    return jsonify(
        [
            {
                "lieferung_id": row.lieferung_id,
                "lieferstatus": row.lieferstatus,
                "versanddatum": row.versanddatum.isoformat() if row.versanddatum else None,
                "bestellung_id": row.bestellung_id,
                "bestellstatus": _normalize_bestellstatus(row.bestellstatus),
                "zieladresse": _format_adresse(row.ziel_strasse, row.ziel_plz, row.ziel_stadt, row.ziel_land),
                "lager_id": row.lager_id,
                "lager_name": row.lager_name,
                "lager_ort": _format_ort(row.lager_stadt, row.lager_land),
            }
            for row in rows
        ]
    )


@api_bp.get("/analysis/join-inner-bestellung-positionen")
def analysis_join_inner_bestellung_positionen():
    rows = (
        db.session.query(
            Bestellung.id.label("bestellung_id"),
            Bestellung.status.label("bestellstatus"),
            OrderItem.id.label("order_item_id"),
            Wein.name.label("wein_name"),
            OrderItem.quantitaet,
            OrderItem.stueckpreis,
        )
        .join(OrderItem, OrderItem.bestellung_id == Bestellung.id)
        .join(Wein, Wein.id == OrderItem.wein_id)
        .order_by(Bestellung.id.asc(), OrderItem.id.asc())
        .all()
    )

    return jsonify(
        {
            "join_typ": "INNER JOIN",
            "daten": [
                {
                    "bestellung_id": row.bestellung_id,
                    "bestellstatus": row.bestellstatus,
                    "order_item_id": row.order_item_id,
                    "wein_name": row.wein_name,
                    "quantitaet": row.quantitaet,
                    "stueckpreis": float(row.stueckpreis),
                }
                for row in rows
            ],
        }
    )


@api_bp.get("/analysis/join-left-kunden-bestellungen")
def analysis_join_left_kunden_bestellungen():
    rows = (
        db.session.query(
            Kunde.id.label("kunde_id"),
            Kunde.vorname,
            Kunde.nachname,
            Bestellung.id.label("bestellung_id"),
            Bestellung.status,
        )
        .outerjoin(Bestellung, Bestellung.kunde_id == Kunde.id)
        .order_by(Kunde.id.asc(), Bestellung.id.asc())
        .all()
    )

    return jsonify(
        {
            "join_typ": "LEFT JOIN",
            "daten": [
                {
                    "kunde_id": row.kunde_id,
                    "vorname": row.vorname,
                    "nachname": row.nachname,
                    "bestellung_id": row.bestellung_id,
                    "bestellstatus": row.status,
                }
                for row in rows
            ],
        }
    )


@api_bp.get("/analysis/join-full-bestellung-lieferung")
def analysis_join_full_bestellung_lieferung():
    rows = (
        db.session.query(
            Bestellung.id.label("bestellung_id"),
            Bestellung.status.label("bestellstatus"),
            Lieferung.id.label("lieferung_id"),
            Lieferung.status.label("lieferstatus"),
        )
        .outerjoin(Lieferung, Lieferung.bestellung_id == Bestellung.id, full=True)
        .order_by(Bestellung.id.asc(), Lieferung.id.asc())
        .all()
    )

    return jsonify(
        {
            "join_typ": "FULL OUTER JOIN",
            "daten": [
                {
                    "bestellung_id": row.bestellung_id,
                    "bestellstatus": row.bestellstatus,
                    "lieferung_id": row.lieferung_id,
                    "lieferstatus": row.lieferstatus,
                }
                for row in rows
            ],
        }
    )


@api_bp.get("/analysis/kennzahlen")
def analysis_kennzahlen():
    sum_item_menge = db.session.query(func.coalesce(func.sum(OrderItem.quantitaet), 0)).scalar() or 0
    mean_wein_preis = db.session.query(func.coalesce(func.avg(Wein.preis), 0.0)).scalar() or 0.0
    count_bestellungen = db.session.query(func.count(Bestellung.id)).scalar() or 0

    missing_telefon = (
        db.session.query(func.count(Kunde.id))
        .filter((Kunde.telefonnummer.is_(None)) | (Kunde.telefonnummer == ""))
        .scalar()
        or 0
    )

    return jsonify(
        {
            "sum_order_item_menge": int(sum_item_menge),
            "mean_wein_preis": float(mean_wein_preis),
            "count_bestellungen": int(count_bestellungen),
            "missing_telefonnummern": int(missing_telefon),
        }
    )


@api_bp.get("/analysis/distinct-rebsorten")
def analysis_distinct_rebsorten():
    rows = db.session.query(Wein.rebsorte).distinct().order_by(Wein.rebsorte.asc()).all()
    return jsonify({"rebsorten": [row.rebsorte for row in rows if row.rebsorte is not None]})


@api_bp.get("/analysis/geschachtelter-join-kundenumsatz")
def analysis_geschachtelter_join_kundenumsatz():
    umsatz_subquery = (
        db.session.query(
            Bestellung.kunde_id.label("kunde_id"),
            func.sum(OrderItem.quantitaet * OrderItem.stueckpreis).label("umsatz"),
        )
        .join(OrderItem, OrderItem.bestellung_id == Bestellung.id)
        .group_by(Bestellung.kunde_id)
        .subquery()
    )

    rows = (
        db.session.query(
            Kunde.id.label("kunde_id"),
            Kunde.vorname,
            Kunde.nachname,
            func.coalesce(umsatz_subquery.c.umsatz, 0).label("umsatz"),
        )
        .outerjoin(umsatz_subquery, umsatz_subquery.c.kunde_id == Kunde.id)
        .order_by(func.coalesce(umsatz_subquery.c.umsatz, 0).desc(), Kunde.id.asc())
        .all()
    )

    return jsonify(
        {
            "beschreibung": "Geschachtelter Join über Subquery (Kundenumsatz)",
            "daten": [
                {
                    "kunde_id": row.kunde_id,
                    "vorname": row.vorname,
                    "nachname": row.nachname,
                    "umsatz": float(row.umsatz),
                }
                for row in rows
            ],
        }
    )


@api_bp.post("/operations/bestellung-komplett")
def operation_bestellung_komplett():
    payload = request.get_json(silent=True) or {}

    items = payload.get("items", [])
    if not items:
        return _json_error("Mindestens eine Position in 'items' ist erforderlich", 400)

    required_fields = ["strasse", "plz", "stadt", "land", "lager_id"]
    missing_fields = [field for field in required_fields if field not in payload]
    if missing_fields:
        return _json_error(f"Fehlende Felder: {', '.join(missing_fields)}", 400)

    try:
        with db.session.begin():
            bestellstatus = _validate_status(payload.get("status", "offen"), BESTELL_STATUS, "Bestellstatus")
            kunde_id = _resolve_kunde_id(payload)
            bestelldatum_raw = str(payload.get("bestelldatum", "")).strip()
            bestelldatum = date.fromisoformat(bestelldatum_raw) if bestelldatum_raw else date.today()

            bestellung = Bestellung(
                kunde_id=kunde_id,
                status=bestellstatus,
                bestelldatum=bestelldatum,
                strasse=str(payload["strasse"]),
                plz=str(payload["plz"]),
                stadt=str(payload["stadt"]),
                land=str(payload["land"]),
            )
            db.session.add(bestellung)
            db.session.flush()

            lager_id = int(payload["lager_id"])

            for item in items:
                if "wein_id" not in item or "quantitaet" not in item:
                    raise ValueError("Jede Position benötigt mindestens 'wein_id' und 'quantitaet'")

                wein_id = int(item["wein_id"])
                quantitaet = int(item["quantitaet"])

                wein = db.session.get(Wein, wein_id)
                if wein is None:
                    raise ValueError(f"Wein mit id={wein_id} wurde nicht gefunden")

                stueckpreis_raw = item.get("stueckpreis")
                if stueckpreis_raw in (None, ""):
                    stueckpreis = float(wein.preis)
                else:
                    stueckpreis = float(stueckpreis_raw)

                bestand = (
                    db.session.query(Lagerbestand)
                    .filter(and_(Lagerbestand.wein_id == wein_id, Lagerbestand.lager_id == lager_id))
                    .with_for_update()
                    .first()
                )

                if bestand is None:
                    raise ValueError(f"Kein Lagerbestand für wein_id={wein_id} im lager_id={lager_id} gefunden")
                if bestand.quantitaet < quantitaet:
                    raise ValueError(
                        f"Nicht genug Bestand für wein_id={wein_id}: vorhanden={bestand.quantitaet}, angefragt={quantitaet}"
                    )

                bestand.quantitaet -= quantitaet

                order_item = OrderItem(
                    bestellung_id=bestellung.id,
                    wein_id=wein_id,
                    quantitaet=quantitaet,
                    stueckpreis=stueckpreis,
                )
                db.session.add(order_item)

        return jsonify({"bestellung_id": bestellung.id, "status": "ok", "lieferung_angelegt": False}), 201

    except ValueError as exc:
        db.session.rollback()
        return _json_error(str(exc), 400)
    except IntegrityError as exc:
        db.session.rollback()
        return _json_error(f"Integritätsfehler: {exc.orig}", 400)


@api_bp.post("/operations/wein-mit-bestand")
def operation_wein_mit_bestand():
    payload = request.get_json(silent=True) or {}

    required = ["name", "rebsorte", "jahrgang", "alkoholgehalt", "preis", "quantitaet"]
    missing = [field for field in required if field not in payload]
    if missing:
        return _json_error(f"Fehlende Felder: {', '.join(missing)}", 400)

    try:
        with db.session.begin():
            region_id = _resolve_region_id(payload)
            lager_id = _resolve_lager_id(payload)

            wein = Wein(
                name=str(payload["name"]),
                rebsorte=str(payload["rebsorte"]),
                jahrgang=int(payload["jahrgang"]),
                alkoholgehalt=float(payload["alkoholgehalt"]),
                preis=float(payload["preis"]),
                region_id=region_id,
                beschreibung=str(payload.get("beschreibung", "")) or None,
                auszeichnungen=str(payload.get("auszeichnungen", "")) or None,
            )
            db.session.add(wein)
            db.session.flush()

            lagerbestand = Lagerbestand(
                wein_id=wein.id,
                lager_id=lager_id,
                quantitaet=int(payload["quantitaet"]),
            )
            db.session.add(lagerbestand)

        return jsonify({"wein_id": wein.id, "status": "ok"}), 201
    except ValueError as exc:
        db.session.rollback()
        return _json_error(str(exc), 400)
    except IntegrityError as exc:
        db.session.rollback()
        return _json_error(f"Integritätsfehler: {exc.orig}", 400)


@api_bp.post("/operations/lieferung-anlegen")
def operation_lieferung_anlegen():
    payload = request.get_json(silent=True) or {}

    required = ["bestellung_id"]
    missing = [field for field in required if field not in payload]
    if missing:
        return _json_error(f"Fehlende Felder: {', '.join(missing)}", 400)

    try:
        bestellung_id = int(payload["bestellung_id"])
        bestellung = db.session.get(Bestellung, bestellung_id)
        if bestellung is None:
            raise ValueError("Bestellung wurde nicht gefunden")

        if _normalize_bestellstatus(bestellung.status) not in ["offen", "in bearbeitung"]:
            raise ValueError("Für diese Bestellung kann keine neue Lieferung angelegt werden")

        existing = db.session.query(Lieferung.id).filter(Lieferung.bestellung_id == bestellung_id).first()
        if existing is not None:
            raise ValueError("Für diese Bestellung existiert bereits eine Lieferung")

        lieferstatus = _validate_status(payload.get("status", "vorbereitet"), LIEFER_STATUS, "Lieferstatus")
        lager_id = _resolve_lager_id_for_lieferung(payload)
        versanddatum_raw = str(payload.get("versanddatum", "")).strip()
        versanddatum = date.fromisoformat(versanddatum_raw) if versanddatum_raw else date.today()

        lieferung = Lieferung(
            bestellung_id=bestellung_id,
            lager_id=lager_id,
            status=lieferstatus,
            versanddatum=versanddatum,
        )
        db.session.add(lieferung)
        bestellung.status = _bestellstatus_from_lieferstatus(lieferstatus)
        db.session.commit()
        return jsonify({"lieferung_id": lieferung.id, "status": "ok"}), 201
    except ValueError as exc:
        db.session.rollback()
        return _json_error(str(exc), 400)
    except IntegrityError as exc:
        db.session.rollback()
        return _json_error(f"Integritätsfehler: {exc.orig}", 400)


@api_bp.patch("/operations/lieferung-status/<int:lieferung_id>")
def operation_lieferung_status_update(lieferung_id: int):
    payload = request.get_json(silent=True) or {}
    if "status" not in payload:
        return _json_error("Feld 'status' ist erforderlich", 400)

    try:
        lieferung = db.session.get(Lieferung, lieferung_id)
        if lieferung is None:
            return _json_error("Lieferung nicht gefunden", 404)

        lieferstatus = _validate_status(payload["status"], LIEFER_STATUS, "Lieferstatus")
        lieferung.status = lieferstatus
        if lieferung.bestellung is not None:
            lieferung.bestellung.status = _bestellstatus_from_lieferstatus(lieferstatus)

        if "versanddatum" in payload and str(payload.get("versanddatum", "")).strip():
            lieferung.versanddatum = date.fromisoformat(str(payload["versanddatum"]).strip())

        db.session.commit()
        return jsonify({"lieferung_id": lieferung.id, "status": "ok"}), 200
    except ValueError as exc:
        db.session.rollback()
        return _json_error(str(exc), 400)
    except IntegrityError as exc:
        db.session.rollback()
        return _json_error(f"Integritätsfehler: {exc.orig}", 400)


@api_bp.post("/operations/seed-mockdaten")
def operation_seed_mockdaten():
    try:
        with db.session.begin():
            region = Region(name="Rheingau", land="Deutschland", subregion="Rüdesheim", beschreibung="Demo-Region")
            db.session.add(region)
            db.session.flush()

            lager = Lager(name="Zentrallager", strasse="Kellerweg 1", plz="65195", stadt="Wiesbaden", land="Deutschland")
            db.session.add(lager)
            db.session.flush()

            kunde = Kunde(
                vorname="Max",
                nachname="Beispiel",
                email=f"max.beispiel.{int(datetime.now().timestamp())}@demo.local",
                telefonnummer="0611-123456",
                kunde_seit=date.today(),
                strasse="Musterstraße 5",
                plz="65183",
                stadt="Wiesbaden",
                land="Deutschland",
            )
            db.session.add(kunde)
            db.session.flush()

            wein = Wein(
                region_id=region.id,
                alkoholgehalt=12.5,
                jahrgang=2022,
                name="Riesling Kabinett",
                rebsorte="Riesling",
                preis=11.9,
                beschreibung="Fruchtig, frisch",
                auszeichnungen=None,
            )
            db.session.add(wein)
            db.session.flush()

            db.session.add(Lagerbestand(wein_id=wein.id, lager_id=lager.id, quantitaet=120))

            bestellung = Bestellung(
                kunde_id=kunde.id,
                status="offen",
                bestelldatum=date.today(),
                strasse="Musterstraße 5",
                plz="65183",
                stadt="Wiesbaden",
                land="Deutschland",
            )
            db.session.add(bestellung)
            db.session.flush()

            db.session.add(
                OrderItem(
                    bestellung_id=bestellung.id,
                    wein_id=wein.id,
                    quantitaet=6,
                    stueckpreis=11.9,
                )
            )

            db.session.add(
                Lieferung(
                    bestellung_id=bestellung.id,
                    lager_id=lager.id,
                    status="vorbereitet",
                    versanddatum=date.today(),
                )
            )

        return jsonify({"status": "ok", "message": "Mockdaten wurden erstellt."}), 201
    except IntegrityError as exc:
        db.session.rollback()
        return _json_error(f"Integritätsfehler: {exc.orig}", 400)


@api_bp.get("/reports/lagerbestand-niedrig")
def report_lagerbestand_niedrig():
    schwelle = int(request.args.get("schwelle", 20))

    rows = (
        db.session.query(
            Lagerbestand.id.label("lagerbestand_id"),
            Lagerbestand.quantitaet,
            Wein.id.label("wein_id"),
            Wein.name.label("wein_name"),
            Lager.id.label("lager_id"),
            Lager.name.label("lager_name"),
        )
        .join(Wein, Wein.id == Lagerbestand.wein_id)
        .join(Lager, Lager.id == Lagerbestand.lager_id)
        .filter(Lagerbestand.quantitaet <= schwelle)
        .order_by(Lagerbestand.quantitaet.asc(), Wein.name.asc())
        .all()
    )

    return jsonify(
        [
            {
                "lagerbestand_id": row.lagerbestand_id,
                "quantitaet": row.quantitaet,
                "wein_id": row.wein_id,
                "wein_name": row.wein_name,
                "lager_id": row.lager_id,
                "lager_name": row.lager_name,
            }
            for row in rows
        ]
    )


@api_bp.get("/reports/bestellungen-status")
def report_bestellungen_status():
    rows = (
        db.session.query(
            Bestellung.status.label("status"),
            func.count(Bestellung.id).label("anzahl"),
        )
        .group_by(Bestellung.status)
        .order_by(Bestellung.status.asc())
        .all()
    )

    return jsonify([{"status": row.status, "anzahl": int(row.anzahl)} for row in rows])


@api_bp.get("/reports/umsatz-pro-wein")
def report_umsatz_pro_wein():
    status = request.args.get("status")
    von = request.args.get("von")
    bis = request.args.get("bis")

    query = (
        db.session.query(
            Wein.id.label("wein_id"),
            Wein.name.label("wein_name"),
            func.coalesce(func.sum(OrderItem.quantitaet * OrderItem.stueckpreis), 0).label("umsatz"),
        )
        .join(OrderItem, OrderItem.wein_id == Wein.id)
        .join(Bestellung, Bestellung.id == OrderItem.bestellung_id)
    )

    if status:
        query = query.filter(Bestellung.status == status)
    if von:
        query = query.filter(Bestellung.bestelldatum >= date.fromisoformat(von))
    if bis:
        query = query.filter(Bestellung.bestelldatum <= date.fromisoformat(bis))

    rows = query.group_by(Wein.id, Wein.name).order_by(func.sum(OrderItem.quantitaet * OrderItem.stueckpreis).desc()).all()

    return jsonify(
        [
            {
                "wein_id": row.wein_id,
                "wein_name": row.wein_name,
                "umsatz": float(row.umsatz),
            }
            for row in rows
        ]
    )


@api_bp.get("/reports/weine-uebersicht")
def report_weine_uebersicht_alias():
    return view_weine_uebersicht()


@api_bp.get("/reports/bestellungen-uebersicht")
def report_bestellungen_uebersicht_alias():
    return view_bestellungen_uebersicht()


@api_bp.get("/reports/lieferungen-uebersicht")
def report_lieferungen_uebersicht_alias():
    return view_lieferungen_uebersicht()
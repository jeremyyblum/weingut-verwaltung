from datetime import date, datetime

from flask import jsonify, request
from sqlalchemy import and_
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Bestellung, Kunde, Lager, Lagerbestand, Lieferung, OrderItem, Region, Wein
from app.api_router import api_bp

from .helpers import (
    ApiError,
    BESTELL_STATUS,
    LIEFER_STATUS,
    bestellstatus_from_lieferstatus,
    json_error,
    normalize_bestellstatus,
    resolve_kunde_id,
    resolve_lager_id,
    resolve_lager_id_for_lieferung,
    resolve_region_id,
    validate_status,
)


def _validate_positive_int(value, field_name: str) -> int:
    parsed = int(value)
    if parsed <= 0:
        raise ValueError(f"Feld '{field_name}' muss groesser als 0 sein")
    return parsed


def _load_bestand_for_lager(lager_id: int, wein_id: int):
    return (
        db.session.query(Lagerbestand)
        .filter(and_(Lagerbestand.wein_id == wein_id, Lagerbestand.lager_id == lager_id))
        .with_for_update()
        .first()
    )


def _validate_items_for_bestellung(items: list[dict], lager_id: int):
    normalized_items = []

    for index, item in enumerate(items, start=1):
        if "wein_id" not in item or "quantitaet" not in item:
            raise ApiError(
                "Jede Position benoetigt mindestens 'wein_id' und 'quantitaet'.",
                400,
                code="invalid_order_item",
                details={"position": index},
            )

        wein_id = int(item["wein_id"])
        quantitaet = _validate_positive_int(item["quantitaet"], f"items[{index}].quantitaet")

        wein = db.session.get(Wein, wein_id)
        if wein is None:
            raise ApiError(
                f"Wein mit id={wein_id} wurde nicht gefunden.",
                400,
                code="wine_not_found",
                details={"position": index, "wein_id": wein_id},
            )

        stueckpreis_raw = item.get("stueckpreis")
        stueckpreis = float(wein.preis) if stueckpreis_raw in (None, "") else float(stueckpreis_raw)
        if stueckpreis < 0:
            raise ApiError(
                "Der Stueckpreis darf nicht negativ sein.",
                400,
                code="invalid_price",
                details={"position": index, "wein_id": wein_id},
            )

        normalized_items.append(
            {
                "position": index,
                "wein_id": wein_id,
                "wein_name": wein.name,
                "quantitaet": quantitaet,
                "stueckpreis": stueckpreis,
            }
        )

    return normalized_items


@api_bp.post("/operations/bestellung-komplett")
def operation_bestellung_komplett():
    payload = request.get_json(silent=True) or {}

    items = payload.get("items", [])
    if not items:
        return json_error("Mindestens eine Position in 'items' ist erforderlich", 400)

    required_fields = ["strasse", "plz", "stadt", "land", "lager_id"]
    missing_fields = [field for field in required_fields if field not in payload]
    if missing_fields:
        return json_error(f"Fehlende Felder: {', '.join(missing_fields)}", 400)

    try:
        with db.session.begin():
            bestellstatus = validate_status(payload.get("status", "offen"), BESTELL_STATUS, "Bestellstatus")
            kunde_id = resolve_kunde_id(payload)
            bestelldatum_raw = str(payload.get("bestelldatum", "")).strip()
            bestelldatum = date.fromisoformat(bestelldatum_raw) if bestelldatum_raw else date.today()
            lager_id = int(payload["lager_id"])

            normalized_items = _validate_items_for_bestellung(items, lager_id)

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

            for item in normalized_items:
                bestand = _load_bestand_for_lager(lager_id, item["wein_id"])

                if bestand is None:
                    raise ApiError(
                        f"Der Wein '{item['wein_name']}' ist im gewaehlten Lager nicht verfuegbar.",
                        400,
                        code="missing_stock",
                        details={
                            "position": item["position"],
                            "wein_id": item["wein_id"],
                            "lager_id": lager_id,
                        },
                    )
                if bestand.quantitaet < item["quantitaet"]:
                    raise ApiError(
                        f"Nicht genug Bestand fuer '{item['wein_name']}' im gewaehlten Lager.",
                        400,
                        code="insufficient_stock",
                        details={
                            "position": item["position"],
                            "wein_id": item["wein_id"],
                            "lager_id": lager_id,
                            "verfuegbar": int(bestand.quantitaet),
                            "angefragt": int(item["quantitaet"]),
                        },
                    )

                bestand.quantitaet -= item["quantitaet"]
                db.session.add(
                    OrderItem(
                        bestellung_id=bestellung.id,
                        wein_id=item["wein_id"],
                        quantitaet=item["quantitaet"],
                        stueckpreis=item["stueckpreis"],
                    )
                )

        return jsonify({"bestellung_id": bestellung.id, "status": "ok", "lieferung_angelegt": False}), 201
    except ValueError as exc:
        db.session.rollback()
        return json_error(str(exc), 400)
    except ApiError as exc:
        db.session.rollback()
        return json_error(exc.message, exc.status_code, code=exc.code, details=exc.details)
    except IntegrityError as exc:
        db.session.rollback()
        return json_error(f"IntegritÃ¤tsfehler: {exc.orig}", 400)


@api_bp.post("/operations/wein-mit-bestand")
def operation_wein_mit_bestand():
    payload = request.get_json(silent=True) or {}

    required = ["name", "rebsorte", "jahrgang", "alkoholgehalt", "preis", "quantitaet"]
    missing = [field for field in required if field not in payload]
    if missing:
        return json_error(f"Fehlende Felder: {', '.join(missing)}", 400)

    try:
        with db.session.begin():
            region_id = resolve_region_id(payload)
            lager_id = resolve_lager_id(payload)
            quantitaet = _validate_positive_int(payload["quantitaet"], "quantitaet")

            wein = Wein(
                name=str(payload["name"]),
                rebsorte=str(payload["rebsorte"]),
                jahrgang=_validate_positive_int(payload["jahrgang"], "jahrgang"),
                alkoholgehalt=float(payload["alkoholgehalt"]),
                preis=float(payload["preis"]),
                region_id=region_id,
                beschreibung=str(payload.get("beschreibung", "")) or None,
                auszeichnungen=str(payload.get("auszeichnungen", "")) or None,
            )
            db.session.add(wein)
            db.session.flush()

            db.session.add(
                Lagerbestand(
                    wein_id=wein.id,
                    lager_id=lager_id,
                    quantitaet=quantitaet,
                )
            )

        return jsonify({"wein_id": wein.id, "status": "ok"}), 201
    except ValueError as exc:
        db.session.rollback()
        return json_error(str(exc), 400)
    except IntegrityError as exc:
        db.session.rollback()
        return json_error(f"IntegritÃ¤tsfehler: {exc.orig}", 400)


@api_bp.post("/operations/lieferung-anlegen")
def operation_lieferung_anlegen():
    payload = request.get_json(silent=True) or {}

    required = ["bestellung_id"]
    missing = [field for field in required if field not in payload]
    if missing:
        return json_error(f"Fehlende Felder: {', '.join(missing)}", 400)

    try:
        bestellung_id = int(payload["bestellung_id"])
        bestellung = db.session.get(Bestellung, bestellung_id)
        if bestellung is None:
            raise ValueError("Bestellung wurde nicht gefunden")

        if normalize_bestellstatus(bestellung.status) not in ["offen", "in bearbeitung"]:
            raise ValueError("FÃ¼r diese Bestellung kann keine neue Lieferung angelegt werden")

        existing = db.session.query(Lieferung.id).filter(Lieferung.bestellung_id == bestellung_id).first()
        if existing is not None:
            raise ValueError("FÃ¼r diese Bestellung existiert bereits eine Lieferung")

        lieferstatus = validate_status(payload.get("status", "vorbereitet"), LIEFER_STATUS, "Lieferstatus")
        lager_id = resolve_lager_id_for_lieferung(payload)
        versanddatum_raw = str(payload.get("versanddatum", "")).strip()
        versanddatum = date.fromisoformat(versanddatum_raw) if versanddatum_raw else date.today()

        if not db.session.query(OrderItem.id).filter(OrderItem.bestellung_id == bestellung_id).first():
            raise ValueError("Fuer diese Bestellung existieren keine Positionen")

        lieferung = Lieferung(
            bestellung_id=bestellung_id,
            lager_id=lager_id,
            status=lieferstatus,
            versanddatum=versanddatum,
        )
        db.session.add(lieferung)
        bestellung.status = bestellstatus_from_lieferstatus(lieferstatus)
        db.session.commit()
        return jsonify({"lieferung_id": lieferung.id, "status": "ok"}), 201
    except ValueError as exc:
        db.session.rollback()
        return json_error(str(exc), 400)
    except IntegrityError as exc:
        db.session.rollback()
        return json_error(f"IntegritÃ¤tsfehler: {exc.orig}", 400)


@api_bp.patch("/operations/lieferung-status/<int:lieferung_id>")
def operation_lieferung_status_update(lieferung_id: int):
    payload = request.get_json(silent=True) or {}
    if "status" not in payload:
        return json_error("Feld 'status' ist erforderlich", 400)

    try:
        lieferung = db.session.get(Lieferung, lieferung_id)
        if lieferung is None:
            return json_error("Lieferung nicht gefunden", 404)

        lieferstatus = validate_status(payload["status"], LIEFER_STATUS, "Lieferstatus")
        lieferung.status = lieferstatus
        if lieferung.bestellung is not None:
            lieferung.bestellung.status = bestellstatus_from_lieferstatus(lieferstatus)

        if "versanddatum" in payload and str(payload.get("versanddatum", "")).strip():
            lieferung.versanddatum = date.fromisoformat(str(payload["versanddatum"]).strip())

        db.session.commit()
        return jsonify({"lieferung_id": lieferung.id, "status": "ok"}), 200
    except ValueError as exc:
        db.session.rollback()
        return json_error(str(exc), 400)
    except IntegrityError as exc:
        db.session.rollback()
        return json_error(f"IntegritÃ¤tsfehler: {exc.orig}", 400)


@api_bp.post("/operations/seed-mockdaten")
def operation_seed_mockdaten():
    try:
        with db.session.begin():
            region = Region(name="Rheingau", land="Deutschland", subregion="RÃ¼desheim", beschreibung="Demo-Region")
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
                strasse="MusterstraÃŸe 5",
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
                strasse="MusterstraÃŸe 5",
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
        return json_error(f"IntegritÃ¤tsfehler: {exc.orig}", 400)

from flask import jsonify, request
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Bestellung, Kunde, Lager, Lagerbestand, Lieferung, OrderItem, Region, Wein
from app.api_router import api_bp

from .helpers import allowed_fields, apply_query_options, coerce_payload, json_error, serialize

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


def get_model_or_none(entity: str):
    return ENTITY_MAP.get(entity)


def validate_lagerbestand_uniqueness(entity: str, payload: dict, current_row_id: int | None = None):
    if entity != "lagerbestaende":
        return None

    wein_id = payload.get("wein_id")
    lager_id = payload.get("lager_id")
    if wein_id in (None, "") or lager_id in (None, ""):
        return None

    query = db.session.query(Lagerbestand).filter(
        Lagerbestand.wein_id == int(wein_id),
        Lagerbestand.lager_id == int(lager_id),
    )
    if current_row_id is not None:
        query = query.filter(Lagerbestand.id != current_row_id)

    existing = query.first()
    if existing is None:
        return None

    return json_error(
        "Fuer dieses Wein-Lager-Paar existiert bereits ein Lagerbestand.",
        400,
        code="duplicate_lagerbestand",
        details={
            "wein_id": int(wein_id),
            "lager_id": int(lager_id),
            "existing_id": int(existing.id),
        },
    )


@api_bp.route("/<path:_any>", methods=["OPTIONS"])
def options_handler(_any: str):
    return "", 204


@api_bp.get("/<entity>")
def list_entities(entity: str):
    model = get_model_or_none(entity)
    if model is None:
        return json_error("Unbekannte EntitÃ¤t", 404)

    query = db.session.query(model)
    query = apply_query_options(query, model)
    rows = query.all()
    return jsonify([serialize(row) for row in rows])


@api_bp.get("/<entity>/<int:row_id>")
def get_entity(entity: str, row_id: int):
    model = get_model_or_none(entity)
    if model is None:
        return json_error("Unbekannte EntitÃ¤t", 404)

    row = db.session.get(model, row_id)
    if row is None:
        return json_error("Datensatz nicht gefunden", 404)

    return jsonify(serialize(row))


@api_bp.post("/<entity>")
def create_entity(entity: str):
    model = get_model_or_none(entity)
    if model is None:
        return json_error("Unbekannte EntitÃ¤t", 404)

    payload = request.get_json(silent=True) or {}
    unknown_fields = set(payload.keys()) - allowed_fields(model)
    if unknown_fields:
        return json_error(f"Unbekannte Felder: {', '.join(sorted(unknown_fields))}", 400)

    duplicate_error = validate_lagerbestand_uniqueness(entity, payload)
    if duplicate_error is not None:
        return duplicate_error

    payload = coerce_payload(model, payload)
    row = model(**payload)
    db.session.add(row)

    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        return json_error(f"IntegritÃ¤tsfehler: {exc.orig}", 400)

    return jsonify(serialize(row)), 201


@api_bp.put("/<entity>/<int:row_id>")
@api_bp.patch("/<entity>/<int:row_id>")
def update_entity(entity: str, row_id: int):
    model = get_model_or_none(entity)
    if model is None:
        return json_error("Unbekannte EntitÃ¤t", 404)

    row = db.session.get(model, row_id)
    if row is None:
        return json_error("Datensatz nicht gefunden", 404)

    payload = request.get_json(silent=True) or {}
    unknown_fields = set(payload.keys()) - allowed_fields(model)
    if unknown_fields:
        return json_error(f"Unbekannte Felder: {', '.join(sorted(unknown_fields))}", 400)

    duplicate_error = validate_lagerbestand_uniqueness(entity, payload, current_row_id=row_id)
    if duplicate_error is not None:
        return duplicate_error

    payload = coerce_payload(model, payload)
    for field_name, value in payload.items():
        setattr(row, field_name, value)

    try:
        db.session.commit()
    except IntegrityError as exc:
        db.session.rollback()
        return json_error(f"IntegritÃ¤tsfehler: {exc.orig}", 400)

    return jsonify(serialize(row))


@api_bp.delete("/<entity>/<int:row_id>")
def delete_entity(entity: str, row_id: int):
    model = get_model_or_none(entity)
    if model is None:
        return json_error("Unbekannte EntitÃ¤t", 404)

    row = db.session.get(model, row_id)
    if row is None:
        return json_error("Datensatz nicht gefunden", 404)

    db.session.delete(row)
    db.session.commit()
    return "", 204

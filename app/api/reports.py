from datetime import date

from flask import jsonify, request
from sqlalchemy import func

from app.extensions import db
from app.models import Bestellung, Lager, Lagerbestand, OrderItem, Wein
from app.api_router import api_bp

from .views import view_bestellungen_uebersicht, view_lieferungen_uebersicht, view_weine_uebersicht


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

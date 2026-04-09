from flask import jsonify
from sqlalchemy import func

from app.extensions import db
from app.models import Bestellung, Kunde, Lager, Lagerbestand, Lieferung, OrderItem, Region, Wein
from app.api_router import api_bp

from .helpers import format_adresse, format_ort, normalize_bestellstatus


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
                "lager_ort": format_ort(row.lager_stadt, row.lager_land) if row.lager_id is not None else None,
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
                "bestellstatus": normalize_bestellstatus(row.bestellstatus),
                "kunde_id": row.kunde_id,
                "kunde_name": " ".join([teil for teil in [row.kunde_vorname, row.kunde_nachname] if teil]).strip() or None,
                "kunde_email": row.kunde_email,
                "kunde_adresse": format_adresse(row.kunde_strasse, row.kunde_plz, row.kunde_stadt, row.kunde_land),
                "lieferadresse": format_adresse(row.liefer_strasse, row.liefer_plz, row.liefer_stadt, row.liefer_land),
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
                "bestellstatus": normalize_bestellstatus(row.bestellstatus),
                "zieladresse": format_adresse(row.ziel_strasse, row.ziel_plz, row.ziel_stadt, row.ziel_land),
                "lager_id": row.lager_id,
                "lager_name": row.lager_name,
                "lager_ort": format_ort(row.lager_stadt, row.lager_land),
            }
            for row in rows
        ]
    )

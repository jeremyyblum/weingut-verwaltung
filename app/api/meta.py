from flask import jsonify

from app.extensions import db
from app.models import Bestellung, Kunde, Lager, Lagerbestand, Lieferung, Region, Wein
from app.api_router import api_bp

from .helpers import BESTELL_STATUS, LIEFER_STATUS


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
    lagerbestaende = (
        db.session.query(
            Lagerbestand.wein_id,
            Lagerbestand.lager_id,
            Lagerbestand.quantitaet,
        )
        .order_by(Lagerbestand.wein_id.asc(), Lagerbestand.lager_id.asc())
        .all()
    )

    bestand_by_wein: dict[int, list[dict]] = {}
    for row in lagerbestaende:
        bestaende = bestand_by_wein.setdefault(int(row.wein_id), [])
        bestaende.append(
            {
                "lager_id": int(row.lager_id),
                "quantitaet": int(row.quantitaet or 0),
                "verfuegbar": int(row.quantitaet or 0) > 0,
            }
        )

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
                    "lagerbestaende": bestand_by_wein.get(int(row.id), []),
                    "verfuegbar": any(
                        bestand["verfuegbar"] for bestand in bestand_by_wein.get(int(row.id), [])
                    ),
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

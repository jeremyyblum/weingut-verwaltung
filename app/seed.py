from datetime import date, timedelta

from sqlalchemy import func

from app.models import Bestellung, Kunde, Lager, Lagerbestand, Lieferung, OrderItem, Region, Wein


def _looks_like_legacy_demo_data(db) -> bool:
    wein_count = db.session.query(func.count(Wein.id)).scalar() or 0
    if wein_count == 0:
        return False

    distinct_wein_namen = db.session.query(Wein.name).distinct().all()
    distinct_regionen = db.session.query(Region.name).distinct().all()
    distinct_lager = db.session.query(Lager.name).distinct().all()

    if len(distinct_wein_namen) != 1 or len(distinct_regionen) != 1 or len(distinct_lager) != 1:
        return False

    only_wein = (distinct_wein_namen[0][0] or "").strip().lower()
    only_region = (distinct_regionen[0][0] or "").strip().lower()
    only_lager = (distinct_lager[0][0] or "").strip().lower()

    if only_wein != "riesling kabinett" or only_region != "rheingau" or only_lager != "zentrallager":
        return False

    non_demo_kunden = db.session.query(Kunde.id).filter(~Kunde.email.like("%@demo.local")).first()
    return non_demo_kunden is None


def _purge_demo_data(db):
    db.session.query(Lieferung).delete()
    db.session.query(OrderItem).delete()
    db.session.query(Bestellung).delete()
    db.session.query(Lagerbestand).delete()
    db.session.query(Wein).delete()
    db.session.query(Kunde).delete()
    db.session.query(Lager).delete()
    db.session.query(Region).delete()
    db.session.commit()


def seed_demo_data_if_empty(db):
    if _looks_like_legacy_demo_data(db):
        _purge_demo_data(db)

    if db.session.query(Wein.id).first() is not None:
        return

    regionen = [
        Region(name="Rheingau", land="Deutschland", subregion="Rüdesheim", beschreibung="Klassische Riesling-Region"),
        Region(name="Mosel", land="Deutschland", subregion="Bernkastel", beschreibung="Steillagen und mineralische Weine"),
        Region(name="Pfalz", land="Deutschland", subregion="Deidesheim", beschreibung="Vielseitige Rebsorten"),
    ]
    db.session.add_all(regionen)
    db.session.flush()

    lager = [
        Lager(name="Zentrallager", strasse="Kellerweg 1", plz="65195", stadt="Wiesbaden", land="Deutschland"),
        Lager(name="Nordlager", strasse="Am Hafen 8", plz="20457", stadt="Hamburg", land="Deutschland"),
    ]
    db.session.add_all(lager)
    db.session.flush()

    kunden = [
        Kunde(
            vorname="Max",
            nachname="Beispiel",
            email="max.beispiel@demo.local",
            telefonnummer="0611-123456",
            kunde_seit=date.today() - timedelta(days=600),
            strasse="Musterstraße 5",
            plz="65183",
            stadt="Wiesbaden",
            land="Deutschland",
        ),
        Kunde(
            vorname="Anna",
            nachname="Schmitt",
            email="anna.schmitt@demo.local",
            telefonnummer="040-555111",
            kunde_seit=date.today() - timedelta(days=300),
            strasse="Elbstraße 10",
            plz="22767",
            stadt="Hamburg",
            land="Deutschland",
        ),
        Kunde(
            vorname="Luca",
            nachname="Meyer",
            email="luca.meyer@demo.local",
            telefonnummer="069-777888",
            kunde_seit=date.today() - timedelta(days=120),
            strasse="Mainkai 22",
            plz="60311",
            stadt="Frankfurt",
            land="Deutschland",
        ),
    ]
    db.session.add_all(kunden)
    db.session.flush()

    weine = [
        Wein(region_id=regionen[0].id, alkoholgehalt=12.5, jahrgang=2022, name="Riesling Kabinett", rebsorte="Riesling", preis=11.9, beschreibung="Frisch und fruchtig", auszeichnungen=None),
        Wein(region_id=regionen[1].id, alkoholgehalt=13.0, jahrgang=2021, name="Spätburgunder Reserve", rebsorte="Spätburgunder", preis=18.5, beschreibung="Kräftig und samtig", auszeichnungen=None),
        Wein(region_id=regionen[2].id, alkoholgehalt=12.0, jahrgang=2023, name="Silvaner trocken", rebsorte="Silvaner", preis=9.8, beschreibung="Leicht und mineralisch", auszeichnungen=None),
        Wein(region_id=regionen[2].id, alkoholgehalt=11.5, jahrgang=2023, name="Grauburgunder", rebsorte="Grauburgunder", preis=10.9, beschreibung="Rund und harmonisch", auszeichnungen=None),
    ]
    db.session.add_all(weine)
    db.session.flush()

    db.session.add_all(
        [
            Lagerbestand(wein_id=weine[0].id, lager_id=lager[0].id, quantitaet=140),
            Lagerbestand(wein_id=weine[0].id, lager_id=lager[1].id, quantitaet=70),
            Lagerbestand(wein_id=weine[1].id, lager_id=lager[0].id, quantitaet=55),
            Lagerbestand(wein_id=weine[2].id, lager_id=lager[1].id, quantitaet=95),
            Lagerbestand(wein_id=weine[3].id, lager_id=lager[0].id, quantitaet=110),
        ]
    )

    b1 = Bestellung(
        kunde_id=kunden[0].id,
        status="offen",
        bestelldatum=date.today() - timedelta(days=4),
        strasse=kunden[0].strasse,
        plz=kunden[0].plz,
        stadt=kunden[0].stadt,
        land=kunden[0].land,
    )
    b2 = Bestellung(
        kunde_id=kunden[1].id,
        status="in bearbeitung",
        bestelldatum=date.today() - timedelta(days=2),
        strasse=kunden[1].strasse,
        plz=kunden[1].plz,
        stadt=kunden[1].stadt,
        land=kunden[1].land,
    )
    b3 = Bestellung(
        kunde_id=kunden[2].id,
        status="abgeschlossen",
        bestelldatum=date.today() - timedelta(days=10),
        strasse=kunden[2].strasse,
        plz=kunden[2].plz,
        stadt=kunden[2].stadt,
        land=kunden[2].land,
    )
    db.session.add_all([b1, b2, b3])
    db.session.flush()

    db.session.add_all(
        [
            OrderItem(bestellung_id=b1.id, wein_id=weine[0].id, quantitaet=6, stueckpreis=11.9),
            OrderItem(bestellung_id=b1.id, wein_id=weine[3].id, quantitaet=3, stueckpreis=10.9),
            OrderItem(bestellung_id=b2.id, wein_id=weine[2].id, quantitaet=12, stueckpreis=9.8),
            OrderItem(bestellung_id=b3.id, wein_id=weine[1].id, quantitaet=4, stueckpreis=18.5),
        ]
    )

    db.session.add_all(
        [
            Lieferung(bestellung_id=b1.id, lager_id=lager[0].id, status="vorbereitet", versanddatum=date.today() - timedelta(days=1)),
            Lieferung(bestellung_id=b2.id, lager_id=lager[1].id, status="versendet", versanddatum=date.today()),
            Lieferung(bestellung_id=b3.id, lager_id=lager[0].id, status="zugestellt", versanddatum=date.today() - timedelta(days=8)),
        ]
    )

    db.session.commit()
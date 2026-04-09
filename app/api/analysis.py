from flask import jsonify
from sqlalchemy import text

from app.extensions import db
from app.api_router import api_bp


def _execute_sql(sql: str):
    return db.session.execute(text(sql)).mappings().all()


@api_bp.get("/analysis/join-inner-bestellung-positionen")
def analysis_join_inner_bestellung_positionen():
    rows = _execute_sql(
        """
        SELECT
            b.id AS bestellung_id,
            b.status AS bestellstatus,
            oi.id AS order_item_id,
            w.name AS wein_name,
            oi.quantitaet AS quantitaet,
            oi.stueckpreis AS stueckpreis
        FROM bestellung AS b
        INNER JOIN order_item AS oi
            ON oi.bestellung_id = b.id
        INNER JOIN wein AS w
            ON w.id = oi.wein_id
        ORDER BY b.id ASC, oi.id ASC
        """
    )

    return jsonify(
        {
            "join_typ": "INNER JOIN",
            "daten": [
                {
                    "bestellung_id": row["bestellung_id"],
                    "bestellstatus": row["bestellstatus"],
                    "order_item_id": row["order_item_id"],
                    "wein_name": row["wein_name"],
                    "quantitaet": row["quantitaet"],
                    "stueckpreis": float(row["stueckpreis"]),
                }
                for row in rows
            ],
        }
    )


@api_bp.get("/analysis/join-left-kunden-bestellungen")
def analysis_join_left_kunden_bestellungen():
    rows = _execute_sql(
        """
        SELECT
            k.id AS kunde_id,
            k.vorname AS vorname,
            k.nachname AS nachname,
            b.id AS bestellung_id,
            b.status AS bestellstatus
        FROM kunde AS k
        LEFT JOIN bestellung AS b
            ON b.kunde_id = k.id
        ORDER BY k.id ASC, b.id ASC
        """
    )

    return jsonify(
        {
            "join_typ": "LEFT JOIN",
            "daten": [
                {
                    "kunde_id": row["kunde_id"],
                    "vorname": row["vorname"],
                    "nachname": row["nachname"],
                    "bestellung_id": row["bestellung_id"],
                    "bestellstatus": row["bestellstatus"],
                }
                for row in rows
            ],
        }
    )


@api_bp.get("/analysis/join-full-bestellung-lieferung")
def analysis_join_full_bestellung_lieferung():
    rows = _execute_sql(
        """
        SELECT
            b.id AS bestellung_id,
            b.status AS bestellstatus,
            l.id AS lieferung_id,
            l.status AS lieferstatus
        FROM bestellung AS b
        FULL OUTER JOIN lieferung AS l
            ON l.bestellung_id = b.id
        ORDER BY b.id ASC NULLS LAST, l.id ASC NULLS LAST
        """
    )

    return jsonify(
        {
            "join_typ": "FULL OUTER JOIN",
            "daten": [
                {
                    "bestellung_id": row["bestellung_id"],
                    "bestellstatus": row["bestellstatus"],
                    "lieferung_id": row["lieferung_id"],
                    "lieferstatus": row["lieferstatus"],
                }
                for row in rows
            ],
        }
    )


@api_bp.get("/analysis/kennzahlen")
def analysis_kennzahlen():
    row = db.session.execute(
        text(
            """
            SELECT
                COALESCE((SELECT SUM(quantitaet) FROM order_item), 0) AS sum_order_item_menge,
                COALESCE((SELECT AVG(preis) FROM wein), 0) AS mean_wein_preis,
                COALESCE((SELECT COUNT(*) FROM bestellung), 0) AS count_bestellungen,
                COALESCE(
                    (
                        SELECT COUNT(*)
                        FROM kunde
                        WHERE telefonnummer IS NULL OR telefonnummer = ''
                    ),
                    0
                ) AS missing_telefonnummern
            """
        )
    ).mappings().one()

    return jsonify(
        {
            "sum_order_item_menge": int(row["sum_order_item_menge"]),
            "mean_wein_preis": float(row["mean_wein_preis"]),
            "count_bestellungen": int(row["count_bestellungen"]),
            "missing_telefonnummern": int(row["missing_telefonnummern"]),
        }
    )


@api_bp.get("/analysis/distinct-rebsorten")
def analysis_distinct_rebsorten():
    rows = _execute_sql(
        """
        SELECT DISTINCT rebsorte
        FROM wein
        WHERE rebsorte IS NOT NULL
        ORDER BY rebsorte ASC
        """
    )
    return jsonify({"rebsorten": [row["rebsorte"] for row in rows]})


@api_bp.get("/analysis/geschachtelter-join-kundenumsatz")
def analysis_geschachtelter_join_kundenumsatz():
    rows = _execute_sql(
        """
        SELECT
            k.id AS kunde_id,
            k.vorname AS vorname,
            k.nachname AS nachname,
            COALESCE(umsatz_pro_kunde.umsatz, 0) AS umsatz
        FROM kunde AS k
        LEFT JOIN (
            SELECT
                b.kunde_id AS kunde_id,
                SUM(oi.quantitaet * oi.stueckpreis) AS umsatz
            FROM bestellung AS b
            INNER JOIN order_item AS oi
                ON oi.bestellung_id = b.id
            GROUP BY b.kunde_id
        ) AS umsatz_pro_kunde
            ON umsatz_pro_kunde.kunde_id = k.id
        ORDER BY COALESCE(umsatz_pro_kunde.umsatz, 0) DESC, k.id ASC
        """
    )

    return jsonify(
        {
            "beschreibung": "Geschachtelter Join über Subquery (Kundenumsatz)",
            "daten": [
                {
                    "kunde_id": row["kunde_id"],
                    "vorname": row["vorname"],
                    "nachname": row["nachname"],
                    "umsatz": float(row["umsatz"]),
                }
                for row in rows
            ],
        }
    )

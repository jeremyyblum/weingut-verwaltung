# Weingut Verwaltung

Ein Uni-Projekt für eine Verwaltungssoftware aus Sicht eines Weinguts.

Wichtig: Das ist **kein Kundenshop**, sondern ein internes Admin-Tool für:
- Weine
- Regionen
- Lager und Lagerbestände
- Kunden
- Bestellungen mit Positionen
- Lieferungen

Die README ist bewusst so geschrieben, dass auch jemand ohne viel Vorwissen schnell versteht:
- wo welche Logik liegt
- wie Backend und Frontend zusammenspielen
- welche fachlichen Szenarien im Projekt umgesetzt sind
- welche Fragen man in Präsentation, Kolloquium oder WAB beantworten können sollte

## Tech-Stack

- Backend: Flask
- ORM: SQLAlchemy
- Datenbank: PostgreSQL
- Frontend: Next.js
- UI: shadcn/ui
- Container: Docker Compose

## Projektziel

Die Anwendung bildet typische Verwaltungsprozesse eines Weinguts ab:
- Wein mit Region und Lagerbestand anlegen
- Bestellungen erfassen
- Bestellpositionen verwalten
- Lieferungen anlegen und Status pflegen
- Lagerbestände überwachen

Das Projekt ist bewusst relativ schlank gehalten, damit es für die Uni gut erklärbar bleibt.

## Projekt starten

### Mit Docker

```powershell
docker compose up --build
```

Danach:
- Frontend: `http://localhost:3000`
- Backend: `http://localhost:5000`
- Healthcheck: `http://localhost:5000/health`

Wenn Port `3000` belegt ist:

```powershell
$env:FRONTEND_PORT=3001
docker compose up --build
```

Dann läuft das Frontend auf `http://localhost:3001`.

## Container-Aufbau

In [docker-compose.yml](/c:/Projects/weingut/docker-compose.yml) sind drei Services definiert:

- `postgres`
  - PostgreSQL-Datenbank
- `backend`
  - Flask-App auf Port `5000`
- `frontend`
  - Next.js-App auf Port `3000`

Das Frontend spricht das Backend über:
- `NEXT_PUBLIC_API_BASE_URL=http://localhost:5000/api`

## Grobe Architektur

### Backend

Der Flask-App-Einstieg liegt in:
- [app/__init__.py](/c:/Projects/weingut/app/__init__.py)

Dort passiert:
- Flask-App erstellen
- Config laden
- SQLAlchemy und Migrationen initialisieren
- Datenbanktabellen anlegen
- Demo-Daten seeden
- API-Blueprint registrieren
- Healthcheck und CORS setzen

Der gemeinsame API-Blueprint liegt in:
- [app/api_router.py](/c:/Projects/weingut/app/api_router.py)

Dort werden die API-Module eingebunden:
- `crud`
- `views`
- `meta`
- `operations`
- `reports`
- `analysis`

### Frontend

Das Frontend liegt in:
- [frontend/app](/c:/Projects/weingut/frontend/app)

Wichtige Seiten:
- [frontend/app/page.js](/c:/Projects/weingut/frontend/app/page.js) = Startseite
- [frontend/app/weine/page.js](/c:/Projects/weingut/frontend/app/weine/page.js)
- [frontend/app/bestellungen/page.js](/c:/Projects/weingut/frontend/app/bestellungen/page.js)
- [frontend/app/lieferungen/page.js](/c:/Projects/weingut/frontend/app/lieferungen/page.js)

Die Seiten enthalten vor allem:
- State
- Daten laden
- Handler
- Orchestrierung

Die Feature-spezifischen Komponenten liegen unter:
- [frontend/components/weine](/c:/Projects/weingut/frontend/components/weine)
- [frontend/components/bestellungen](/c:/Projects/weingut/frontend/components/bestellungen)
- [frontend/components/lieferungen](/c:/Projects/weingut/frontend/components/lieferungen)

Die allgemeinen UI-Bausteine liegen unter:
- [frontend/components/ui](/c:/Projects/weingut/frontend/components/ui)

## Wo liegt was?

### Backend-Dateien

- [app/models](/c:/Projects/weingut/app/models)
  - SQLAlchemy-Modelle
  - zentrale Entitäten des Datenmodells
- [app/api/crud.py](/c:/Projects/weingut/app/api/crud.py)
  - generische CRUD-Endpunkte für Standardtabellen
- [app/api/views.py](/c:/Projects/weingut/app/api/views.py)
  - zusammengesetzte Übersichten für das Frontend
  - hier stecken viele Join-basierte Listen
- [app/api/meta.py](/c:/Projects/weingut/app/api/meta.py)
  - Formulardaten für Selects und Eingabehilfen
- [app/api/operations.py](/c:/Projects/weingut/app/api/operations.py)
  - fachliche Operationen
  - z. B. Bestellung komplett anlegen
- [app/api/reports.py](/c:/Projects/weingut/app/api/reports.py)
  - Auswertungen / Berichte
- [app/api/analysis.py](/c:/Projects/weingut/app/api/analysis.py)
  - explizite Analyse- und SQL-Beispiele für die Uni
- [app/seed.py](/c:/Projects/weingut/app/seed.py)
  - Demo-Daten für Regionen, Lager, Kunden, Weine, Bestellungen, Lieferungen

### Frontend-Dateien

- [frontend/app/weine/page.js](/c:/Projects/weingut/frontend/app/weine/page.js)
  - lädt Weindaten
  - steuert Suche, Sortierung und Dialog
- [frontend/app/bestellungen/page.js](/c:/Projects/weingut/frontend/app/bestellungen/page.js)
  - steuert Bestelllogik, Validierung und Löschen
- [frontend/app/lieferungen/page.js](/c:/Projects/weingut/frontend/app/lieferungen/page.js)
  - steuert Lieferungen, Statuswechsel und Dialog

Feature-Struktur im Frontend ist überall gleich:
- `*-search-section.jsx`
- `*-list-section.jsx`
- `*-form-dialog.jsx`
- `helpers.js`

Bei `bestellungen` zusätzlich:
- [bestellungen-form-sections.jsx](/c:/Projects/weingut/frontend/components/bestellungen/bestellungen-form-sections.jsx)
  - weil das Bestellformular fachlich am komplexesten ist

## Datenmodell

Die zentralen Modelle liegen in:
- [app/models/wein.py](/c:/Projects/weingut/app/models/wein.py)
- [app/models/region.py](/c:/Projects/weingut/app/models/region.py)
- [app/models/lager.py](/c:/Projects/weingut/app/models/lager.py)
- [app/models/lagerbestand.py](/c:/Projects/weingut/app/models/lagerbestand.py)
- [app/models/kunde.py](/c:/Projects/weingut/app/models/kunde.py)
- [app/models/bestellung.py](/c:/Projects/weingut/app/models/bestellung.py)
- [app/models/order_item.py](/c:/Projects/weingut/app/models/order_item.py)
- [app/models/lieferung.py](/c:/Projects/weingut/app/models/lieferung.py)

Fachliche Logik dahinter:
- Ein `Wein` gehört zu einer `Region`
- Ein `Lagerbestand` verbindet `Wein` und `Lager`
- Eine `Bestellung` gehört zu einem `Kunden`
- Eine `Bestellung` hat mehrere `OrderItem`s
- Eine `Lieferung` gehört zu einer `Bestellung`
- Eine `Lieferung` nutzt ein `Lager`

## Wie funktioniert das Backend?

### 1. Standarddaten per CRUD

Für einfache Tabellen gibt es generische Endpunkte wie:
- `GET /api/weine`
- `POST /api/weine`
- `DELETE /api/weine/<id>`

Das Gleiche gilt für:
- `regionen`
- `kunden`
- `lager`
- `lagerbestaende`
- `bestellungen`
- `order_items`
- `lieferungen`

Diese Standardlogik liegt in:
- [app/api/crud.py](/c:/Projects/weingut/app/api/crud.py)

### 2. Zusammengesetzte Ansichten

Für das Frontend werden oft nicht Rohdaten aus einer Tabelle gebraucht, sondern zusammengesetzte Übersichten.

Beispiele:
- `GET /api/views/weine-uebersicht`
- `GET /api/views/bestellungen-uebersicht`
- `GET /api/views/lieferungen-uebersicht`

Diese Endpunkte:
- joinen mehrere Tabellen
- formatieren Daten frontendfreundlich
- geben genau die Daten zurück, die in der GUI gebraucht werden

### 3. Form-Metadaten

Damit das Frontend Select-Felder füllen kann, gibt es Meta-Endpunkte:
- `GET /api/meta/wein-form`
- `GET /api/meta/bestellung-form`
- `GET /api/meta/lieferung-form`

Diese liefern z. B.:
- Regionen
- Lager
- Kunden
- verfügbare Weine

### 4. Fachliche Operationen

Manche Prozesse sind mehr als nur ein simples `POST`.

Beispiele:
- `POST /api/operations/bestellung-komplett`
- `POST /api/operations/wein-mit-bestand`
- `POST /api/operations/lieferung-anlegen`
- `PATCH /api/operations/lieferung-status/<id>`

Diese liegen in:
- [app/api/operations.py](/c:/Projects/weingut/app/api/operations.py)

### 5. Wo steht im Projekt echtes SQL?

Ja, im Projekt gibt es jetzt auch bewusst sichtbares SQL.

Wichtig ist die Unterscheidung:
- Der normale Anwendungsbetrieb nutzt oft SQLAlchemy
- Die prüfungsrelevanten Analyseabfragen sind explizit als Raw SQL umgesetzt

Die Raw-SQL-Abfragen liegen in:
- [app/api/analysis.py](/c:/Projects/weingut/app/api/analysis.py)

Dort stehen echte SQL-Statements mit:
- `SELECT`
- `INNER JOIN`
- `LEFT JOIN`
- `FULL OUTER JOIN`
- `GROUP BY`
- `SUM`, `AVG`, `COUNT`
- `SELECT DISTINCT`
- Subquery / geschachtelter Join

Das ist für die Uni wichtig, weil man damit nicht nur das Ergebnis zeigen kann, sondern auch die eigentliche SQL-Form der Abfrage.

## Wie funktioniert das Frontend?

Das Frontend ist ein Admin-UI mit drei Hauptbereichen:

### Weine
- Weinbestand sehen
- Wein anlegen
- Region wählen oder neu anlegen
- Rebsorte wählen oder neu anlegen

### Bestellungen
- Bestellungen durchsuchen
- Bestellung mit Positionen anlegen
- Kunde auswählen oder neu anlegen
- Lager auswählen
- verfügbare Weine pro Lager berücksichtigen

### Lieferungen
- Lieferübersicht anzeigen
- Lieferung anlegen
- Status ändern
- Lieferung löschen

Das Frontend selbst enthält keine SQL-Logik.
Es:
- lädt Daten vom Backend
- zeigt sie an
- sendet Formulardaten zurück
- zeigt Fehler an

## Typischer Datenfluss

Beispiel: Bestellung anlegen

1. Frontend lädt Form-Metadaten über `meta/bestellung-form`
2. Benutzer wählt Kunde, Lager und Positionen
3. Frontend validiert die Eingaben grob
4. Frontend sendet die Bestellung an `POST /api/operations/bestellung-komplett`
5. Backend prüft:
   - Kunde
   - Lager
   - Weine
   - Lagerbestand
6. Backend speichert alles in einer Transaktion
7. Frontend lädt die Übersicht neu

## Wichtige Uni-Punkte, die im Projekt beantwortbar sind

### 1. Fachlicher Kontext der Domäne

Domäne: Weingut-Verwaltung.

Typische Geschäftsobjekte:
- Wein
- Region
- Kunde
- Lager
- Lagerbestand
- Bestellung
- Bestellposition
- Lieferung

Typische Geschäftsprozesse:
- Wein einlagern
- Bestand pflegen
- Bestellung aufnehmen
- Lieferung vorbereiten und versenden

### 2. Dritte Normalform

Das Modell ist bewusst relational getrennt:
- Regionen liegen nicht direkt mehrfach im Wein
- Lagerdaten liegen nicht direkt im Wein
- Lagerbestand ist eigene Beziehung zwischen Wein und Lager
- Bestellpositionen sind von Bestellungen getrennt
- Lieferungen sind getrennt von Bestellungen

Warum das sinnvoll ist:
- weniger Redundanz
- weniger Inkonsistenzen
- Änderungen an Region, Lager oder Kunde müssen nicht an vielen Stellen doppelt gepflegt werden

Vergleich mit einer typischen Excel-Tabelle:
- In Excel würde man oft alles in eine große Liste schreiben
- Das führt schnell zu doppelten Daten
- Änderungen werden fehleranfällig
- Joins und Beziehungen sind nicht sauber modelliert

### 3. Use Cases / Daily Ops

Typische Anwendungsszenarien:
- neuer Wein wird angelegt und einem Lagerbestand zugeordnet
- Kunde bestellt mehrere Weine
- Bestellung wird gespeichert
- Lieferung wird später separat angelegt
- Versandstatus wird aktualisiert

### 4. Verwendete Join-Arten

Explizite Analyse-Endpunkte:
- `INNER JOIN`
  - `GET /api/analysis/join-inner-bestellung-positionen`
- `LEFT JOIN`
  - `GET /api/analysis/join-left-kunden-bestellungen`
- `FULL OUTER JOIN`
  - `GET /api/analysis/join-full-bestellung-lieferung`

Außerdem in den Frontend-Views:
- `OUTER JOIN`s in den Übersichts-Endpunkten
- geschachtelte bzw. mehrstufige Joins in Analyse- und View-Abfragen

Die drei wichtigsten Join-Beispiele stehen jetzt auch direkt als Raw SQL in:
- [app/api/analysis.py](/c:/Projects/weingut/app/api/analysis.py)

### 5. Aggregationen und Analyse

Explizite Analyse-Endpunkte:
- `GET /api/analysis/kennzahlen`
  - `SUM`
  - `AVG`
  - `COUNT`
  - Missing Values, z. B. fehlende Telefonnummern
- `GET /api/analysis/distinct-rebsorten`
  - `SELECT DISTINCT`
- `GET /api/analysis/geschachtelter-join-kundenumsatz`
  - Beispiel für geschachtelte / komplexere Join-Struktur

Auch diese Analyse-Endpunkte sind jetzt im Backend mit echtem SQL formuliert und nicht nur über ORM ausgedrückt.

### 6. Transaktionen und Integrität

Wichtigster Endpoint:
- `POST /api/operations/bestellung-komplett`

Warum Transaktion?
- Eine Bestellung besteht aus mehreren Schritten
- ohne Transaktion könnte z. B. die Bestellung gespeichert werden, aber die Lagerbestandsänderung fehlschlagen
- dann hätte man inkonsistente Daten

Mit Transaktion:
- alles erfolgreich -> Commit
- ein Fehler -> Rollback

## Fragen, die dein Kollege beantworten können sollte

### Architektur
- Warum habt ihr Flask für das Backend gewählt?
- Warum Next.js für das Frontend?
- Warum SQLAlchemy?
- Warum PostgreSQL?
- Warum ist die App in Backend, Frontend und Datenbank getrennt?

### Datenmodell
- Welche Hauptentitäten gibt es?
- Wie hängen Wein, Lager und Lagerbestand zusammen?
- Warum gibt es `Bestellung` und `OrderItem` getrennt?
- Warum ist `Lieferung` eine eigene Entität?
- Wo sieht man die dritte Normalform in eurem Modell?

### Backend
- Wo werden die Endpunkte registriert?
- Wo liegen CRUD-Endpunkte?
- Wo liegen spezielle Geschäftslogiken?
- Wo liegen Analyse-Endpunkte für die Uni?
- Wo werden Demo-Daten erzeugt?
- Welche Abfragen stehen explizit als Raw SQL im Code?

### Frontend
- Warum sind die `page.js`-Dateien inzwischen kleiner?
- Was liegt in `helpers.js`?
- Was liegt in `*-list-section.jsx`?
- Was liegt in `*-form-dialog.jsx`?
- Warum ist `bestellungen` komplexer als `weine` und `lieferungen`?

### Fachlich
- Wie wird Lagerbestand geprüft?
- Wie wird verhindert, dass eine Bestellung mehr Bestand verbraucht als vorhanden ist?
- Warum wird die Lieferung separat von der Bestellung angelegt?
- Welche SQL-/Join-/Analyse-Beispiele könnt ihr zeigen?

## Empfehlte Reihenfolge für die Erklärung im Gespräch

Wenn dein Kollege das Projekt jemandem erklären muss, ist diese Reihenfolge sinnvoll:

1. Fachliches Ziel
   - Verwaltungssoftware für ein Weingut
2. Datenmodell
   - Wein, Kunde, Lager, Bestellung, Lieferung
3. Technische Architektur
   - Flask + SQLAlchemy + PostgreSQL + Next.js
4. Backend-Struktur
   - CRUD, Views, Meta, Operations, Analysis
5. Frontend-Struktur
   - drei Hauptseiten + Feature-Komponenten
6. Ein kompletter Use Case
   - z. B. Bestellung anlegen
7. Uni-relevante Datenbankthemen
   - Normalform, Joins, Aggregationen, Transaktion

## Wichtige Hinweise zum aktuellen Stand

- Die aktive API-Struktur läuft über [app/api_router.py](/c:/Projects/weingut/app/api_router.py) und die Module in [app/api](/c:/Projects/weingut/app/api).
- [app/routes.py](/c:/Projects/weingut/app/routes.py) ist Altbestand und nicht mehr der zentrale Einstieg der laufenden API.
- Das Frontend wurde featureweise aufgeteilt, damit `page.js` nicht zu groß und unübersichtlich wird.
- Die Demo-Daten werden automatisch gesetzt, wenn die Datenbank leer ist.

## Future Work

Sinnvolle Erweiterungen, die aktuell noch nicht oder nur teilweise enthalten sind:
- Benutzer- und Rollenverwaltung
- Authentifizierung
- feinere Reporting-Seiten im Frontend
- erweiterte Filter und Exporte
- bessere Produktionsreife für den Next-Production-Build
- Validierung und Logging noch weiter ausbauen

## Kurzfassung in einem Satz

Das Projekt ist eine nachvollziehbar aufgebaute Weingut-Verwaltungssoftware mit sauber getrenntem Datenmodell, einer modularen Flask-API und einem Next.js-Admin-Frontend, die sich gut eignet, um Normalisierung, Joins, Aggregationen und Transaktionen praktisch zu zeigen.

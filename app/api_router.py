from flask import Blueprint

api_bp = Blueprint("api", __name__)

# Route-Module importieren, damit alle Endpunkte am gemeinsamen Blueprint registriert werden.
from app.api import analysis, crud, meta, operations, reports, views  # noqa: F401,E402

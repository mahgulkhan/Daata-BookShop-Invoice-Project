"""Flask routes. Business rules stay here, storage lives in db.py."""
import hmac
import logging
import uuid

from flask import Flask, Response, jsonify, request, send_from_directory

import config
import db

logging.basicConfig(
    level=config.LOG_LEVEL,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger("invoice.app")

app = Flask(__name__, static_folder="static", static_url_path="")
db.init_db()


@app.before_request
def require_login():
    if not config.APP_PASSWORD:
        return None
    auth = request.authorization
    ok = (
        auth
        and hmac.compare_digest(auth.username, config.APP_USER)
        and hmac.compare_digest(auth.password or "", config.APP_PASSWORD)
    )
    if not ok:
        log.warning("Rejected login from %s", request.remote_addr)
        return Response("Login required", 401, {"WWW-Authenticate": 'Basic realm="Invoices"'})
    return None


def clean(body):
    """Validate the invoice and strip fields the server controls."""
    if not isinstance(body, dict):
        return None, "Invalid request"
    if not str(body.get("cust", "")).strip():
        return None, "Customer name is required"
    if not body.get("items"):
        return None, "Add at least one item"
    data = {k: v for k, v in body.items() if k not in ("id", "saved")}
    return data, None


def error(msg, code):
    return jsonify(error=msg), code


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/invoices")
def list_all():
    return jsonify(db.list_invoices())


@app.post("/api/invoices")
def create():
    data, err = clean(request.get_json(silent=True))
    if err:
        return error(err, 400)
    inv = db.save_invoice("i" + uuid.uuid4().hex[:12], data)
    log.info("Created invoice %s for %s", inv["id"], data["cust"])
    return jsonify(inv), 201


@app.put("/api/invoices/<inv_id>")
def update(inv_id):
    if not db.get_invoice(inv_id):
        return error("Invoice not found", 404)
    data, err = clean(request.get_json(silent=True))
    if err:
        return error(err, 400)
    inv = db.save_invoice(inv_id, data)
    log.info("Updated invoice %s", inv_id)
    return jsonify(inv)


@app.delete("/api/invoices/<inv_id>")
def remove(inv_id):
    if not db.delete_invoice(inv_id):
        return error("Invoice not found", 404)
    log.info("Deleted invoice %s", inv_id)
    return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT, debug=config.DEBUG)

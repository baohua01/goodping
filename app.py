from datetime import datetime, timezone
from typing import Any

from flask import Flask, jsonify, request

from engine import evaluate_ticket
from store import InMemoryStore

app = Flask(__name__)
db = InMemoryStore()


@app.post("/events")
def ingest_event():
    payload: dict[str, Any] = request.get_json(force=True, silent=False)
    ticket_risk = evaluate_ticket(payload, db)
    db.save_ticket(payload, ticket_risk)

    return jsonify(
        {
            "ok": True,
            "ticket_id": payload.get("ticket_id"),
            "risk_score": ticket_risk["risk_score"],
            "reasons": ticket_risk["reasons"],
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
    )


@app.get("/alerts")
def list_alerts():
    cashier_id = request.args.get("cashier_id")
    min_score = int(request.args.get("min_score", "50"))
    alerts = db.query_alerts(cashier_id=cashier_id, min_score=min_score)
    return jsonify({"count": len(alerts), "alerts": alerts})


@app.get("/daily-summary")
def daily_summary():
    summary = db.daily_summary()
    return jsonify(summary)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=True)

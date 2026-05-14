from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any


class InMemoryStore:
    def __init__(self) -> None:
        self.tickets: list[dict[str, Any]] = []
        self.member_index: dict[tuple[str, str], list[datetime]] = defaultdict(list)

    @staticmethod
    def _parse_ts(ts: str) -> datetime:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc)

    def save_ticket(self, ticket: dict[str, Any], risk: dict[str, Any]) -> None:
        row = {**ticket, **risk}
        self.tickets.append(row)

        cashier_id = str(ticket.get("cashier_id", ""))
        member_id = str(ticket.get("member_id", ""))
        if cashier_id and member_id:
            self.member_index[(cashier_id, member_id)].append(self._parse_ts(ticket["timestamp"]))

    def member_freq(self, cashier_id: str, member_id: str, minutes: int) -> int:
        arr = self.member_index.get((cashier_id, member_id), [])
        if not arr:
            return 0

        now = arr[-1]
        low = now - timedelta(minutes=minutes)
        return sum(1 for x in arr if x >= low)

    def query_alerts(self, cashier_id: str | None, min_score: int) -> list[dict[str, Any]]:
        result = [t for t in self.tickets if int(t.get("risk_score", 0)) >= min_score]
        if cashier_id:
            result = [t for t in result if str(t.get("cashier_id")) == cashier_id]
        return result

    def daily_summary(self) -> dict[str, Any]:
        by_cashier: dict[str, dict[str, Any]] = {}
        for t in self.tickets:
            cid = str(t.get("cashier_id", "UNKNOWN"))
            by_cashier.setdefault(cid, {"ticket_count": 0, "high_risk_count": 0, "avg_risk": 0.0, "_sum": 0})
            by_cashier[cid]["ticket_count"] += 1
            by_cashier[cid]["_sum"] += int(t.get("risk_score", 0))
            if int(t.get("risk_score", 0)) >= 70:
                by_cashier[cid]["high_risk_count"] += 1

        for cid, obj in by_cashier.items():
            obj["avg_risk"] = round(obj["_sum"] / max(1, obj["ticket_count"]), 2)
            del obj["_sum"]

        return {"cashiers": by_cashier, "total_tickets": len(self.tickets)}

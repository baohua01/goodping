from datetime import datetime, timezone
from typing import Any


def _parse_ts(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(timezone.utc)


def evaluate_ticket(ticket: dict[str, Any], db) -> dict[str, Any]:
    score = 0
    reasons: list[str] = []

    items = ticket.get("items", [])
    missed_scan = sum(max(0, int(i.get("qty", 0)) - int(i.get("scan_qty", 0))) for i in items)
    if missed_scan >= 1:
        score += 40
        reasons.append(f"R1: 漏扫疑似 {missed_scan} 件")

    op_noise = int(ticket.get("void_count", 0)) + int(ticket.get("rescan_count", 0))
    if op_noise >= 4:
        score += 20
        reasons.append(f"R2: 取消+重扫过高 ({op_noise})")

    high_discount = any(float(i.get("discount_rate", 0)) >= 0.35 for i in items)
    if high_discount:
        score += 20
        reasons.append("R3: 存在高折扣商品")

    refund_amount = float(ticket.get("refund_amount", 0))
    ts = _parse_ts(ticket.get("timestamp"))
    if refund_amount >= 80 and 20 <= ts.hour <= 23:
        score += 10
        reasons.append(f"R4: 晚间高额退款 {refund_amount:.2f}")

    cashier_id = str(ticket.get("cashier_id", ""))
    member_id = str(ticket.get("member_id", ""))
    if member_id and db.member_freq(cashier_id, member_id, minutes=60) >= 3:
        score += 10
        reasons.append("R5: 同会员短时高频出现")

    return {
        "risk_score": min(score, 100),
        "reasons": reasons,
    }


import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.device import Device
from app.models.ping_history import PingHistory
from app.services.ping import ping_host

logger = logging.getLogger("uvicorn.error")

MONITOR_INTERVAL_SECONDS = 60
MAX_HISTORY_PER_DEVICE = 1000
MAX_PARALLEL_PINGS = 10


def save_ping_result(db: Session, device_id: int, result: dict):
    db.add(PingHistory(
        device_id=device_id,
        status=result["status"],
        latency_ms=result["latency_ms"]
    ))
    db.commit()

    old_ids = (
        db.query(PingHistory.id)
        .filter(PingHistory.device_id == device_id)
        .order_by(
            PingHistory.checked_at.desc(),
            PingHistory.id.desc()
        )
        .offset(MAX_HISTORY_PER_DEVICE)
        .all()
    )

    if old_ids:
        db.query(PingHistory).filter(
            PingHistory.id.in_([row[0] for row in old_ids])
        ).delete(synchronize_session=False)
        db.commit()


def ping_many(targets: list[tuple[int, str]]):
    if not targets:
        return []

    with ThreadPoolExecutor(max_workers=MAX_PARALLEL_PINGS) as pool:
        results = list(pool.map(
            lambda target: ping_host(target[1]),
            targets
        ))

    return [
        (target[0], result)
        for target, result in zip(targets, results)
    ]


def run_monitoring_cycle() -> int:
    db = SessionLocal()

    try:
        devices = (
            db.query(Device.id, Device.ip_address)
            .filter(
                Device.ip_address.isnot(None),
                Device.ip_address != ""
            )
            .all()
        )

        targets = [(device.id, device.ip_address) for device in devices]

        for device_id, result in ping_many(targets):
            save_ping_result(db, device_id, result)

        return len(targets)

    finally:
        db.close()


async def monitoring_loop():
    logger.info(
        "Monitoring started (interval: %s s)",
        MONITOR_INTERVAL_SECONDS
    )

    while True:
        try:
            count = await asyncio.to_thread(run_monitoring_cycle)
            logger.info(
                "Monitoring cycle done: %s device(s) checked",
                count
            )
        except Exception:
            logger.exception("Monitoring cycle failed")

        await asyncio.sleep(MONITOR_INTERVAL_SECONDS)

"""Poll the PostgreSQL email outbox and deliver queued BINA notifications.

Continuous background worker:
    python -m scripts.email_outbox_worker

Bounded cron invocation (process up to 20 jobs, then exit):
    python -m scripts.email_outbox_worker --max-jobs 20
"""
import argparse
import logging
import signal
import time
from datetime import datetime, timedelta, timezone

from sqlalchemy import and_, or_, select

from app.database import SessionLocal
from app.models import NotificationEmailOutbox
from app.notification_service import _send_notification_email

logger = logging.getLogger("bina.email_worker")
POLL_SECONDS = 3
MAX_ATTEMPTS = 8
LEASE_MINUTES = 5
_running = True


def _stop(_signum, _frame):
    global _running
    _running = False


def process_one() -> bool:
    now = datetime.now(timezone.utc)
    stale_before = now - timedelta(minutes=LEASE_MINUTES)
    with SessionLocal() as db:
        job = db.execute(
            select(NotificationEmailOutbox)
            .where(
                or_(
                    and_(
                        NotificationEmailOutbox.status == "queued",
                        NotificationEmailOutbox.attempts < MAX_ATTEMPTS,
                        NotificationEmailOutbox.available_at <= now,
                    ),
                    and_(
                        NotificationEmailOutbox.status == "processing",
                        NotificationEmailOutbox.locked_at < stale_before,
                    ),
                ),
            )
            .order_by(NotificationEmailOutbox.available_at, NotificationEmailOutbox.created_at)
            .with_for_update(skip_locked=True)
            .limit(1)
        ).scalar_one_or_none()
        if job is None:
            return False
        if job.status == "processing" and job.attempts >= MAX_ATTEMPTS:
            job.status = "failed"
            job.locked_at = None
            job.last_error = "retry_limit_exceeded"
            db.commit()
            return True
        job.status = "processing"
        job.attempts += 1
        job.locked_at = now
        job.last_error = None
        payload = {
            "recipient": job.recipient,
            "language": job.language,
            "title": job.title,
            "message": job.message,
        }
        job_id = job.id
        attempt = job.attempts
        db.commit()

    delivered = _send_notification_email(**payload)
    with SessionLocal() as db:
        job = db.get(NotificationEmailOutbox, job_id)
        if job is None:
            return True
        job.locked_at = None
        if delivered:
            job.status = "sent"
            job.sent_at = datetime.now(timezone.utc)
            job.last_error = None
        elif attempt >= MAX_ATTEMPTS:
            job.status = "failed"
            job.last_error = "provider_delivery_failed"
        else:
            delay_seconds = min(3600, 30 * (2 ** (attempt - 1)))
            job.status = "queued"
            job.available_at = datetime.now(timezone.utc) + timedelta(seconds=delay_seconds)
            job.last_error = "provider_delivery_failed"
        db.commit()
    return True


def run_batch(max_jobs: int) -> int:
    """Process at most max_jobs due messages and return the number handled."""
    processed = 0
    while _running and processed < max_jobs:
        if not process_one():
            break
        processed += 1
    return processed


def main(argv=None):
    parser = argparse.ArgumentParser(description="Process BINA's durable email outbox.")
    parser.add_argument(
        "--max-jobs",
        type=int,
        default=None,
        help="Exit after processing at most this many jobs (for scheduled runs).",
    )
    args = parser.parse_args(argv)
    if args.max_jobs is not None and args.max_jobs < 1:
        parser.error("--max-jobs must be at least 1")

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)
    logger.info("BINA email outbox processor started")

    if args.max_jobs is not None:
        try:
            processed = run_batch(args.max_jobs)
        except Exception as exc:
            # Never log payloads, recipient addresses, credentials, or provider response bodies.
            logger.error("Email outbox batch failed (%s)", type(exc).__name__)
            return 1
        logger.info("BINA email outbox batch finished; processed=%s", processed)
        return 0

    while _running:
        try:
            if not process_one():
                time.sleep(POLL_SECONDS)
        except Exception as exc:
            # Never log payloads, recipient addresses, credentials, or provider response bodies.
            logger.error("Email outbox worker cycle failed (%s)", type(exc).__name__)
            time.sleep(POLL_SECONDS)
    logger.info("BINA email outbox worker stopped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

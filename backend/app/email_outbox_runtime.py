"""Run the durable email outbox inside the existing API process.

This avoids a separate paid Render worker. On Render's free web plan the
processor runs while the API instance is awake; queued email waits while the
service is asleep and resumes after the next request wakes it.
"""
import asyncio
import logging

logger = logging.getLogger("bina.email_worker.runtime")
POLL_SECONDS = 3


async def run_email_outbox_worker() -> None:
    # Import lazily so API startup does not load worker dependencies unnecessarily.
    from scripts.email_outbox_worker import process_one

    while True:
        try:
            # process_one uses synchronous SQLAlchemy and HTTP; keep it off the
            # event loop so normal API requests remain responsive.
            processed = await asyncio.to_thread(process_one)
            if not processed:
                await asyncio.sleep(POLL_SECONDS)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            # Never log recipients, message content, provider responses or secrets.
            logger.error("Embedded email outbox cycle failed (%s)", type(exc).__name__)
            await asyncio.sleep(POLL_SECONDS)

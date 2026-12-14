import asyncio

import pytest

from app import email_outbox_runtime


def test_embedded_worker_runs_outbox_processing_off_event_loop(monkeypatch):
    calls = []

    async def fake_to_thread(function):
        calls.append(function)
        return False

    async def stop_after_idle(_seconds):
        raise asyncio.CancelledError()

    monkeypatch.setattr(email_outbox_runtime.asyncio, "to_thread", fake_to_thread)
    monkeypatch.setattr(email_outbox_runtime.asyncio, "sleep", stop_after_idle)

    with pytest.raises(asyncio.CancelledError):
        asyncio.run(email_outbox_runtime.run_email_outbox_worker())

    assert len(calls) == 1
    assert calls[0].__name__ == "process_one"

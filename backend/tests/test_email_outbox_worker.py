from scripts import email_outbox_worker


def test_run_batch_stops_at_configured_limit(monkeypatch):
    calls = []

    def fake_process_one():
        calls.append(True)
        return True

    monkeypatch.setattr(email_outbox_worker, "process_one", fake_process_one)

    assert email_outbox_worker.run_batch(3) == 3
    assert len(calls) == 3


def test_run_batch_stops_when_queue_is_empty(monkeypatch):
    calls = []

    def fake_process_one():
        calls.append(True)
        return False

    monkeypatch.setattr(email_outbox_worker, "process_one", fake_process_one)

    assert email_outbox_worker.run_batch(20) == 0
    assert len(calls) == 1

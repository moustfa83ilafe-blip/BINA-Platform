from sqlalchemy.exc import IntegrityError

from app.routers.maintenance import _log_integrity_error


class FakeDiagnostic:
    constraint_name = "uq_requests_org_number"


class FakeDatabaseError(Exception):
    sqlstate = "23505"
    diag = FakeDiagnostic()


def test_integrity_error_logs_stage_sqlstate_and_constraint_without_sql_parameters(caplog):
    secret_value = "do-not-log-this-user-value"
    error = IntegrityError(
        "INSERT INTO maintenance_requests ...",
        {"request_number": secret_value},
        FakeDatabaseError(secret_value),
    )

    _log_integrity_error("maintenance_request_insert", error)

    assert "maintenance_request_insert" in caplog.text
    assert "23505" in caplog.text
    assert "uq_requests_org_number" in caplog.text
    assert secret_value not in caplog.text
    assert "INSERT INTO" not in caplog.text

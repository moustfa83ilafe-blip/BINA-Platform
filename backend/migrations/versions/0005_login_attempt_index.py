"""Add index for login-attempt retention cleanup.

Revision ID: 0005_login_attempt_idx
Revises: 0004_files_login_throttle
"""
from alembic import op
import sqlalchemy as sa

revision = "0005_login_attempt_idx"
down_revision = "0004_files_login_throttle"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if not inspector.has_table("login_attempts", schema="bina"):
        raise RuntimeError("Expected bina.login_attempts from revision 0004.")
    indexes = {
        index["name"]
        for index in sa.inspect(bind).get_indexes("login_attempts", schema="bina")
    }
    if "idx_login_attempts_window_started_at" not in indexes:
        op.create_index(
            "idx_login_attempts_window_started_at",
            "login_attempts",
            ["window_started_at"],
            schema="bina",
        )


def downgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if inspector.has_table("login_attempts", schema="bina"):
        indexes = {
            index["name"]
            for index in sa.inspect(bind).get_indexes("login_attempts", schema="bina")
        }
        if "idx_login_attempts_window_started_at" in indexes:
            op.drop_index(
                "idx_login_attempts_window_started_at",
                table_name="login_attempts",
                schema="bina",
            )

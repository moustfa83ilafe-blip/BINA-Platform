"""Persist attachment bytes in PostgreSQL and add database-backed login throttling.

Revision ID: 0004_durable_files_login_throttle
Revises: 0003_material_cost_split
"""
from alembic import op
import sqlalchemy as sa

revision = "0004_files_login_throttle"
down_revision = "0003_material_cost_split"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    attachment_columns = {column["name"] for column in inspector.get_columns("attachments", schema="bina")}
    if "content" not in attachment_columns:
        op.add_column("attachments", sa.Column("content", sa.LargeBinary(), nullable=True), schema="bina")

    if not inspector.has_table("login_attempts", schema="bina"):
        op.create_table(
            "login_attempts",
            sa.Column("key_hash", sa.String(length=64), primary_key=True),
            sa.Column("failure_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
            sa.Column("window_started_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
            sa.Column("blocked_until", sa.DateTime(timezone=True), nullable=True),
            schema="bina",
        )
    indexes = {index["name"] for index in sa.inspect(bind).get_indexes("login_attempts", schema="bina")}
    if "idx_login_attempts_blocked_until" not in indexes:
        op.create_index("idx_login_attempts_blocked_until", "login_attempts", ["blocked_until"], schema="bina")
    if "idx_login_attempts_window_started_at" not in indexes:
        op.create_index("idx_login_attempts_window_started_at", "login_attempts", ["window_started_at"], schema="bina")


def downgrade() -> None:
    op.drop_index("idx_login_attempts_blocked_until", table_name="login_attempts", schema="bina")
    op.drop_table("login_attempts", schema="bina")
    op.drop_column("attachments", "content", schema="bina")

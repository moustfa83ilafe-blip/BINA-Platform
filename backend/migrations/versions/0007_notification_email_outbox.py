"""Create durable transactional email outbox.

Revision ID: 0007_notification_email_outbox
Revises: 0006_notification_message_i18n
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0007_notification_email_outbox"
down_revision = "0006_notification_message_i18n"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "notification_email_outbox",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False,
                  server_default=sa.text("gen_random_uuid()")),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("recipient", sa.String(length=254), nullable=False),
        sa.Column("language", sa.String(length=2), nullable=False),
        sa.Column("title", sa.String(length=250), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False,
                  server_default=sa.text("'queued'")),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("available_at", sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.func.now()),
        sa.Column("locked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.String(length=120), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["organization_id"], ["bina.organizations.id"],
                                name="fk_notification_email_outbox_org", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id", name="pk_notification_email_outbox"),
        schema="bina",
    )
    op.create_index(
        "idx_notification_email_outbox_due",
        "notification_email_outbox",
        ["status", "available_at", "created_at"],
        schema="bina",
    )


def downgrade() -> None:
    op.drop_index("idx_notification_email_outbox_due",
                  table_name="notification_email_outbox", schema="bina")
    op.drop_table("notification_email_outbox", schema="bina")

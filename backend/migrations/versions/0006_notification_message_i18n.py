"""Add localized notification message bodies.

Revision ID: 0006_notification_message_i18n
Revises: 0005_login_attempt_idx
"""
from alembic import op
import sqlalchemy as sa

revision = "0006_notification_message_i18n"
down_revision = "0005_login_attempt_idx"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    columns = {column["name"] for column in sa.inspect(bind).get_columns("notifications", schema="bina")}
    if "message_en" not in columns:
        op.add_column("notifications", sa.Column("message_en", sa.Text(), nullable=True), schema="bina")
    if "message_fr" not in columns:
        op.add_column("notifications", sa.Column("message_fr", sa.Text(), nullable=True), schema="bina")


def downgrade() -> None:
    bind = op.get_bind()
    columns = {column["name"] for column in sa.inspect(bind).get_columns("notifications", schema="bina")}
    if "message_fr" in columns:
        op.drop_column("notifications", "message_fr", schema="bina")
    if "message_en" in columns:
        op.drop_column("notifications", "message_en", schema="bina")

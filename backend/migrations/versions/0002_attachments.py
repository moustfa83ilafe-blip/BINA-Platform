"""Add private tenant-scoped file attachments.

Revision ID: 0002_attachments
Revises: 0001_initial
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0002_attachments"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "attachments",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("organization_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("uploaded_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("entity_type", sa.String(length=30), nullable=False),
        sa.Column("entity_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("stored_filename", sa.String(length=80), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("file_size > 0 AND file_size <= 10485760", name="chk_attachments_file_size"),
        sa.CheckConstraint("entity_type IN ('building', 'asset', 'maintenance', 'work_order')", name="chk_attachments_entity_type"),
        sa.ForeignKeyConstraint(
            ["uploaded_by", "organization_id"],
            ["bina.users.id", "bina.users.organization_id"],
            name="fk_attachments_uploader_same_org",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("stored_filename"),
        schema="bina",
    )
    op.create_index(
        "idx_attachments_org_entity",
        "attachments",
        ["organization_id", "entity_type", "entity_id"],
        schema="bina",
    )


def downgrade() -> None:
    op.drop_index("idx_attachments_org_entity", table_name="attachments", schema="bina")
    op.drop_table("attachments", schema="bina")

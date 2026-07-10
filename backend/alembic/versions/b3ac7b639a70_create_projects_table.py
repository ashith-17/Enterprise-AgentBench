"""create projects table

Revision ID: b3ac7b639a70
Revises: 4e0d58104929
Create Date: 2026-07-10 01:00:12.763867
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b3ac7b639a70"
down_revision: Union[str, Sequence[str], None] = "4e0d58104929"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Upgrade schema.
    """

    op.create_table(
        "projects",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("organization_id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.String(length=1000), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["organization_id"],
            ["organizations.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_projects_id"),
        "projects",
        ["id"],
        unique=False,
    )


def downgrade() -> None:
    """
    Downgrade schema.
    """

    op.drop_index(
        op.f("ix_projects_id"),
        table_name="projects",
    )

    op.drop_table("projects")
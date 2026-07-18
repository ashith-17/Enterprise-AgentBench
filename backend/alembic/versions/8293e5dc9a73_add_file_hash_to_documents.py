"""add file hash to documents

Revision ID: 8293e5dc9a73
Revises: 0fe937860772
Create Date: 2026-07-16 18:23:51.206777

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8293e5dc9a73'
down_revision: Union[str, Sequence[str], None] = '0fe937860772'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Upgrade schema.
    """

    op.add_column(
        "documents",
        sa.Column(
            "file_hash",
            sa.String(length=64),
            nullable=True,
        ),
    )

    op.create_unique_constraint(
        "uq_documents_file_hash",
        "documents",
        ["file_hash"],
    )


def downgrade() -> None:
    """
    Downgrade schema.
    """

    op.drop_constraint(
        "uq_documents_file_hash",
        "documents",
        type_="unique",
    )

    op.drop_column(
        "documents",
        "file_hash",
    )

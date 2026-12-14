"""add priorite to colis

Revision ID: 868a1236a4ed
Revises: bcb4ec260b4c
Create Date: 2026-12-14 14:06:21.140490

"""
from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = '868a1236a4ed'
down_revision: Union[str, Sequence[str], None] = 'bcb4ec260b4c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

priorite_enum = sa.Enum('normale', 'urgente', name='priorite_colis')


def upgrade() -> None:
    """Upgrade schema."""
    priorite_enum.create(op.get_bind(), checkfirst=True)
    op.add_column('colis', sa.Column('priorite', priorite_enum, server_default='normale', nullable=False))
    op.create_index(op.f('ix_colis_priorite'), 'colis', ['priorite'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f('ix_colis_priorite'), table_name='colis')
    op.drop_column('colis', 'priorite')
    priorite_enum.drop(op.get_bind(), checkfirst=True)

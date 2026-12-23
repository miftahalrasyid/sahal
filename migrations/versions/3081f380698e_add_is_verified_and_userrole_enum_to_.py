"""Add is_verified and UserRole enum to users

Revision ID: 3081f380698e
Revises: 238ace02de5c
Create Date: 2026-12-23 15:47:50.587168

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '3081f380698e'
down_revision = '238ace02de5c'
branch_labels = None
depends_on = None


def upgrade():
    # 1. Add is_verified as nullable first so existing rows don't violate NOT NULL
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(sa.Column('is_verified', sa.Boolean(), nullable=True))

    # 2. Mark all existing user records as verified (TRUE)
    op.execute("UPDATE users SET is_verified = TRUE")

    # 3. Enforce NOT NULL on is_verified and apply the UserRole enum constraint
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column('is_verified', existing_type=sa.Boolean(), nullable=False)
        batch_op.alter_column(
            'role',
            existing_type=sa.VARCHAR(length=50),
            type_=sa.Enum('user', 'admin', name='userrole', native_enum=False),
            existing_nullable=False,
        )


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.alter_column(
            'role',
            existing_type=sa.Enum('user', 'admin', name='userrole', native_enum=False),
            type_=sa.VARCHAR(length=50),
            existing_nullable=False,
        )
        batch_op.drop_column('is_verified')

    # ### end Alembic commands ###

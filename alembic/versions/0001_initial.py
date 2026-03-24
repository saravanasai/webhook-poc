"""initial

Revision ID: 0001_initial
Revises: 
Create Date: 2026-03-24 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # enums
    # create enum types only if they do not already exist (avoid DuplicateObject on retries)
    op.execute("""
    DO $$
    BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'txn_type') THEN
            CREATE TYPE txn_type AS ENUM ('AUTOPAY','BUY','SELL');
        END IF;
    END$$;
    """)
    op.execute("""
    DO $$
    BEGIN
        IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'wallet_type') THEN
            CREATE TYPE wallet_type AS ENUM ('gold','silver');
        END IF;
    END$$;
    """)
    # use create_type=False to avoid SQLAlchemy attempting to create the enum
    # since we created them above with conditional DO blocks
    txn_type = sa.Enum('AUTOPAY', 'BUY', 'SELL', name='txn_type', create_type=False)
    wallet_type = sa.Enum('gold', 'silver', name='wallet_type', create_type=False)

    # users
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('phone', sa.String(length=32), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=True),
    )
    op.create_index(op.f('ix_users_phone'), 'users', ['phone'], unique=False)
    op.create_unique_constraint('uq_users_phone', 'users', ['phone'])

    # transaction_requests
    op.create_table(
        'transaction_requests',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('request_id', sa.String(length=128), nullable=False),
        sa.Column('payload', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index(op.f('ix_transaction_requests_request_id'), 'transaction_requests', ['request_id'], unique=False)
    op.create_unique_constraint('uq_transaction_requests_request_id', 'transaction_requests', ['request_id'])

    # transaction_executions
    op.create_table(
        'transaction_executions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('payment_id', sa.String(length=128), nullable=False),
        sa.Column('status', sa.String(length=32), nullable=False, server_default='PENDING'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()')),
    )
    op.create_index(op.f('ix_transaction_executions_payment_id'), 'transaction_executions', ['payment_id'], unique=False)
    op.create_unique_constraint('uq_transaction_executions_payment_id', 'transaction_executions', ['payment_id'])

    # transactions
    op.create_table(
        'transactions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('txn_id', sa.String(length=128), nullable=False),
        sa.Column('status', sa.String(length=32), nullable=False, server_default='PENDING'),
        sa.Column('amount', sa.Numeric(12, 2), nullable=False),
        sa.Column('product_name', sa.String(length=255), nullable=True),
        sa.Column('txn_type', txn_type, nullable=False),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('payment_id', sa.String(length=128), sa.ForeignKey('transaction_executions.payment_id'), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=True),
    )
    op.create_index(op.f('ix_transactions_txn_id'), 'transactions', ['txn_id'], unique=False)
    op.create_unique_constraint('uq_transactions_txn_id', 'transactions', ['txn_id'])
    op.create_unique_constraint('uq_transactions_payment_id', 'transactions', ['payment_id'])

    # wallets
    op.create_table(
        'wallets',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('wallet_type', wallet_type, nullable=False),
        sa.Column('qty', sa.Numeric(20, 8), nullable=False, server_default='0'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=True),
    )


def downgrade():
    op.drop_table('wallets')
    op.drop_constraint('uq_transactions_payment_id', 'transactions', type_='unique')
    op.drop_constraint('uq_transactions_txn_id', 'transactions', type_='unique')
    op.drop_index(op.f('ix_transactions_txn_id'), table_name='transactions')
    op.drop_table('transactions')
    op.drop_index(op.f('ix_transaction_executions_payment_id'), table_name='transaction_executions')
    op.drop_table('transaction_executions')
    op.drop_index(op.f('ix_transaction_requests_request_id'), table_name='transaction_requests')
    op.drop_table('transaction_requests')
    op.drop_index(op.f('ix_users_phone'), table_name='users')
    op.drop_constraint('uq_users_phone', 'users', type_='unique')
    op.drop_table('users')
    # drop enums
    wallet_type = sa.Enum(name='wallet_type')
    wallet_type.drop(op.get_bind(), checkfirst=True)
    txn_type = sa.Enum(name='txn_type')
    txn_type.drop(op.get_bind(), checkfirst=True)

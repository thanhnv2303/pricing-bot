"""Create initial pricing bot tables."""

import sqlalchemy as sa
from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("chat_users", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("platform", sa.String(32)))
    op.create_table("chat_channels", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("platform", sa.String(32)))
    op.create_table("conversation_messages", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("text", sa.Text()))
    op.create_table("price_pairs", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("normalized_symbol", sa.String(32)))
    op.create_table("price_quotes", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("status", sa.String(32)))
    op.create_table("price_requests", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("status", sa.String(32)))
    op.create_table("bot_responses", sa.Column("id", sa.Integer(), primary_key=True), sa.Column("text", sa.Text()))


def downgrade() -> None:
    for table in ("bot_responses", "price_requests", "price_quotes", "price_pairs", "conversation_messages", "chat_channels", "chat_users"):
        op.drop_table(table)

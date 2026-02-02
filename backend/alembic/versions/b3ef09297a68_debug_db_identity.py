"""debug_db_identity

Revision ID: b3ef09297a68
Revises: 89994620b194
Create Date: 2026-02-02 08:26:51.121444

"""
from alembic import op
import sqlalchemy as sa

revision = "b3ef09297a68"
down_revision = "89994620b194"
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()
    result = conn.execute(
        sa.text(
            """
            SELECT
                current_database() AS db,
                current_schema() AS schema,
                current_user AS user;
            """
        )
    ).fetchone()

    print(
        f"[ALEMBIC DB CHECK] db={result.db}, schema={result.schema}, user={result.user}"
    )


def downgrade():
    pass

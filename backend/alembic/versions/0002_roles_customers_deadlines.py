from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "0002_roles_customers_deadlines"
down_revision = "0001_init"
branch_labels = None
depends_on = None


def upgrade():
    # requests: добавляем колонки
    with op.batch_alter_table("requests", schema=None) as batch_op:
        batch_op.add_column(sa.Column("customer_user_id", sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column("due_at", sa.DateTime(), nullable=True))
        batch_op.add_column(sa.Column("extended_due_at", sa.DateTime(), nullable=True))

        # FK через batch (SQLite поддержит через copy&move)
        batch_op.create_foreign_key(
            "fk_requests_customer_user_id_users",
            "users",
            ["customer_user_id"],
            ["id"],
            ondelete="SET NULL",
        )


def downgrade():
    with op.batch_alter_table("requests", schema=None) as batch_op:
        batch_op.drop_constraint("fk_requests_customer_user_id_users", type_="foreignkey")
        batch_op.drop_column("extended_due_at")
        batch_op.drop_column("due_at")
        batch_op.drop_column("customer_user_id")

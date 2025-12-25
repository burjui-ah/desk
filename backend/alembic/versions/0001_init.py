from alembic import op
import sqlalchemy as sa

revision = "0001_init"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("full_name", sa.String(length=200), nullable=False),
        sa.Column("login", sa.String(length=100), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.UniqueConstraint("login", name="uq_users_login"),
    )
    op.create_index("ix_users_login", "users", ["login"])

    op.create_table(
        "requests",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("request_number", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("equipment_type", sa.String(length=120), nullable=False),
        sa.Column("device_model", sa.String(length=120), nullable=False),
        sa.Column("problem_description", sa.Text(), nullable=False),
        sa.Column("customer_full_name", sa.String(length=200), nullable=False),
        sa.Column("customer_phone", sa.String(length=50), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("responsible_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("start_repair_at", sa.DateTime(), nullable=True),
        sa.Column("end_repair_at", sa.DateTime(), nullable=True),
        sa.UniqueConstraint("request_number", name="uq_requests_number"),
    )
    op.create_index("ix_requests_number", "requests", ["request_number"])
    op.create_index("ix_requests_status", "requests", ["status"])

    op.create_table(
        "request_comments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("request_id", sa.Integer(), sa.ForeignKey("requests.id", ondelete="CASCADE"), nullable=False),
        sa.Column("author_user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("comment_text", sa.Text(), nullable=False),
    )
    op.create_index("ix_comments_request", "request_comments", ["request_id"])

    op.create_table(
        "request_spare_parts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("request_id", sa.Integer(), sa.ForeignKey("requests.id", ondelete="CASCADE"), nullable=False),
        sa.Column("part_name", sa.String(length=200), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("ordered_at", sa.DateTime(), nullable=False),
        sa.Column("received_at", sa.DateTime(), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
    )
    op.create_index("ix_parts_request", "request_spare_parts", ["request_id"])

def downgrade() -> None:
    op.drop_index("ix_parts_request", table_name="request_spare_parts")
    op.drop_table("request_spare_parts")
    op.drop_index("ix_comments_request", table_name="request_comments")
    op.drop_table("request_comments")
    op.drop_index("ix_requests_status", table_name="requests")
    op.drop_index("ix_requests_number", table_name="requests")
    op.drop_table("requests")
    op.drop_index("ix_users_login", table_name="users")
    op.drop_table("users")

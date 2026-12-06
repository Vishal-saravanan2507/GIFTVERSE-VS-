"""initial giftverse schema

Revision ID: 20261206
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision="20261206"
down_revision=None
branch_labels=None
depends_on=None

def upgrade():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
    from sqlmodel import SQLModel
    from app.main import engine
    SQLModel.metadata.create_all(bind=engine)

def downgrade():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
    from sqlmodel import SQLModel
    from app.main import engine
    SQLModel.metadata.drop_all(bind=engine)

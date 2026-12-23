"""Reconstructed initial ClassPulse phase-1 schema."""
from alembic import op
from app.db.base import Base
from app import models
revision="0001_initial"
down_revision=None
branch_labels=None
depends_on=None
def upgrade():
 Base.metadata.create_all(bind=op.get_bind(),checkfirst=True)
def downgrade():
 Base.metadata.drop_all(bind=op.get_bind(),checkfirst=True)

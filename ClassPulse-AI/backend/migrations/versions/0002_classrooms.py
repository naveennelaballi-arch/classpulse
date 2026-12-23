"""Create classroom, enrollment, attendance and audit tables (additive)."""
from alembic import op
from app.models import Classroom,Enrollment,Attendance,Audit
revision='0002_classrooms'
down_revision='0001_initial'
branch_labels=None
depends_on=None
def upgrade():
 for table in [Classroom.__table__,Enrollment.__table__,Attendance.__table__,Audit.__table__]:
  table.create(bind=op.get_bind(),checkfirst=True)
def downgrade():
 for table in [Audit.__table__,Attendance.__table__,Enrollment.__table__,Classroom.__table__]:
  table.drop(bind=op.get_bind(),checkfirst=True)

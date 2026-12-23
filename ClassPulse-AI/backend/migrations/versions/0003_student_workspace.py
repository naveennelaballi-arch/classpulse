"""Create lecture notes, QR attendance and notification read records."""
from alembic import op
from app.models import LectureNote,CheckinSession,NotificationRead
revision='0003_student_workspace'
down_revision='0002_classrooms'
branch_labels=None
depends_on=None
def upgrade():
 for table in [LectureNote.__table__,CheckinSession.__table__,NotificationRead.__table__]:
  table.create(bind=op.get_bind(),checkfirst=True)
def downgrade():
 for table in [NotificationRead.__table__,CheckinSession.__table__,LectureNote.__table__]:
  table.drop(bind=op.get_bind(),checkfirst=True)

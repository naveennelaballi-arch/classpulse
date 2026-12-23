from sqlalchemy import String,Integer,Boolean,ForeignKey,BigInteger,UniqueConstraint,CheckConstraint
from sqlalchemy.orm import Mapped,mapped_column
from .db.base import Base
class Department(Base):
 __tablename__='cp_departments'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 department_name:Mapped[str]=mapped_column(String(100),unique=True)
class User(Base):
 __tablename__='cp_users'
 __table_args__=(CheckConstraint("role in ('admin','teacher','student')"),)
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 email:Mapped[str]=mapped_column(String(254),unique=True,index=True)
 name:Mapped[str]=mapped_column(String(100))
 password_hash:Mapped[str]=mapped_column(String(300),default='')
 role:Mapped[str]=mapped_column(String(10))
 department_id:Mapped[int|None]=mapped_column(ForeignKey('cp_departments.id'),nullable=True)
 institution_id:Mapped[str|None]=mapped_column(String(80),nullable=True,unique=True)
 verified:Mapped[bool]=mapped_column(Boolean,default=False)
 active:Mapped[bool]=mapped_column(Boolean,default=True)
 token_version:Mapped[int]=mapped_column(Integer,default=0)
class Challenge(Base):
 __tablename__='cp_otp_challenges'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 email:Mapped[str]=mapped_column(String(254),index=True)
 purpose:Mapped[str]=mapped_column(String(16))
 code_hash:Mapped[str]=mapped_column(String(64))
 expires:Mapped[int]=mapped_column(BigInteger)
 sent:Mapped[int]=mapped_column(BigInteger)
 attempts:Mapped[int]=mapped_column(Integer,default=0)
 consumed:Mapped[bool]=mapped_column(Boolean,default=False)
 __table_args__=(UniqueConstraint('email','purpose'),)
class RateLimit(Base):
 __tablename__='cp_otp_limits'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 identifier:Mapped[str]=mapped_column(String(254))
 hour:Mapped[int]=mapped_column(BigInteger)
 count:Mapped[int]=mapped_column(Integer,default=0)
 __table_args__=(UniqueConstraint('identifier','hour'),)

class Classroom(Base):
 __tablename__='cp_classrooms'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 name:Mapped[str]=mapped_column(String(100))
 code:Mapped[str]=mapped_column(String(30),unique=True)
 department_id:Mapped[int]=mapped_column(ForeignKey('cp_departments.id'))
 teacher_id:Mapped[int]=mapped_column(ForeignKey('cp_users.id'))
 schedule:Mapped[str]=mapped_column(String(150),default='')
 active:Mapped[bool]=mapped_column(Boolean,default=True)

class Enrollment(Base):
 __tablename__='cp_enrollments'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 classroom_id:Mapped[int]=mapped_column(ForeignKey('cp_classrooms.id'))
 student_id:Mapped[int]=mapped_column(ForeignKey('cp_users.id'))
 __table_args__=(UniqueConstraint('classroom_id','student_id'),)

class Attendance(Base):
 __tablename__='cp_attendance'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 classroom_id:Mapped[int]=mapped_column(ForeignKey('cp_classrooms.id'))
 student_id:Mapped[int]=mapped_column(ForeignKey('cp_users.id'))
 date:Mapped[str]=mapped_column(String(10))
 status:Mapped[str]=mapped_column(String(10))
 marked_by:Mapped[int]=mapped_column(ForeignKey('cp_users.id'))
 __table_args__=(UniqueConstraint('classroom_id','student_id','date'),CheckConstraint("status in ('present','absent','late','excused')"))

class Audit(Base):
 __tablename__='cp_audit'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 actor_id:Mapped[int]=mapped_column(ForeignKey('cp_users.id'))
 action:Mapped[str]=mapped_column(String(60))
 target:Mapped[str]=mapped_column(String(100))
 created_at:Mapped[int]=mapped_column(BigInteger)

class LectureNote(Base):
 __tablename__='cp_lecture_notes'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 classroom_id:Mapped[int]=mapped_column(ForeignKey('cp_classrooms.id'))
 author_id:Mapped[int]=mapped_column(ForeignKey('cp_users.id'))
 title:Mapped[str]=mapped_column(String(140))
 body:Mapped[str]=mapped_column(String(16000))
 allow_ai:Mapped[bool]=mapped_column(Boolean,default=False)
 created_at:Mapped[int]=mapped_column(BigInteger)

class CheckinSession(Base):
 __tablename__='cp_checkin_sessions'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 classroom_id:Mapped[int]=mapped_column(ForeignKey('cp_classrooms.id'))
 owner_id:Mapped[int]=mapped_column(ForeignKey('cp_users.id'))
 token_hash:Mapped[str]=mapped_column(String(64),unique=True,index=True)
 date:Mapped[str]=mapped_column(String(10))
 expires:Mapped[int]=mapped_column(BigInteger)
 active:Mapped[bool]=mapped_column(Boolean,default=True)

class NotificationRead(Base):
 __tablename__='cp_notification_reads'
 id:Mapped[int]=mapped_column(Integer,primary_key=True)
 user_id:Mapped[int]=mapped_column(ForeignKey('cp_users.id'))
 key:Mapped[str]=mapped_column(String(100))
 __table_args__=(UniqueConstraint('user_id','key'),)

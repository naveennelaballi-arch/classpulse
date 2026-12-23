import base64,io
from datetime import date
from fastapi.testclient import TestClient
from app import main
from app import student
from app.db.base import Base
from app.db.session import SessionLocal,engine
from app.models import User,Department
from sqlalchemy import select
from openpyxl import load_workbook

def test_student_workspace(monkeypatch):
 assert engine.dialect.name=='sqlite'
 Base.metadata.drop_all(engine)
 codes={}
 monkeypatch.setattr(main,'NAVEEN_ADMIN','admin-test@example.com')
 monkeypatch.setattr(main,'NAVEEN_HASH',main.PWD.hash('SyntheticStrongAdmin!'))
 monkeypatch.setattr(main,'send_otp',lambda email,code,purpose:codes.__setitem__((email,purpose),code))
 # A fake generator tests privacy boundaries and response routing; separate live provider smoke test uses invented study text.
 received=[]
 monkeypatch.setattr(student,'gemini',lambda db,u,inst,prompt:received.append(prompt) or 'Synthetic explanation from model')
 with TestClient(main.app) as c:
  with SessionLocal() as db:
   d=db.scalar(select(Department).where(Department.department_name=='General'))
   for name,email,role,inst in [('Test Teacher','teacher-demo@example.com','teacher','T01'),('Test Student','student-demo@example.com','student','S01'),('Unenrolled Student','unenrolled@example.com','student','S02')]:
    db.add(User(name=name,email=email,role=role,department_id=d.id,institution_id=inst,verified=True,active=True,password_hash=main.PWD.hash('SyntheticStudentPassword!')))
   db.commit()
   teacher=db.scalar(select(User).where(User.email=='teacher-demo@example.com'));pupil=db.scalar(select(User).where(User.email=='student-demo@example.com'));did=d.id;tid=teacher.id;sid=pupil.id
  def login(email,password='SyntheticStudentPassword!'):
   r=c.post('/api/auth/login',json={'email':email,'password':password});assert r.status_code==200,r.text
   if r.json()['next']=='otp':assert c.post('/api/auth/verify',json={'email':email,'purpose':'login','code':codes[email,'login']}).status_code==200
  def logout():assert c.post('/api/auth/logout').status_code==200
  login('admin-test@example.com','SyntheticStrongAdmin!')
  r=c.post('/api/classes',json={'name':'Python Demo','code':'PY101','department_id':did,'teacher_id':tid,'schedule':'Monday 10 AM'});assert r.status_code==200,r.text;cid=r.json()['id']
  assert c.post(f'/api/classes/{cid}/enrollments',json={'student_id':sid}).status_code==200
  logout();login('teacher-demo@example.com')
  assert c.post('/api/notes/draft',json={'text':'Functions organize reusable code. A function can receive parameters. A return statement sends a result.'}).status_code==200
  n=c.post(f'/api/classes/{cid}/notes',json={'title':'Python Functions','body':'Python functions organize reusable code. Parameters are values passed to functions. The return statement sends a result to the caller.','allow_ai':True});assert n.status_code==200,n.text
  p=c.post(f'/api/classes/{cid}/notes',json={'title':'Private topic','body':'A private quokka is only a test example and is not approved for Gemini sharing.','allow_ai':False});assert p.status_code==200
  r=c.post(f'/api/classes/{cid}/checkin/start',json={'duration':10});assert r.status_code==200,r.text;qr=r.json()
  assert base64.b64decode(qr['qr'].split(',')[1]).startswith(b'\x89PNG')
  logout();login('student-demo@example.com')
  assert c.get('/api/student/timetable').json()[0]['schedule']=='Monday 10 AM'
  assert len(c.get('/api/notes').json())==2
  a=c.post('/api/student/ask',json={'question':'Explain Python functions','use_gemini':True});assert a.status_code==200,a.text
  assert a.json()['mode'].startswith('Gemini') and 'Python' in received[-1]
  count=len(received);a=c.post('/api/student/ask',json={'question':'What is a private quokka?', 'use_gemini':True})
  assert a.status_code==200 and len(received)==count and 'not approved' in a.json()['mode']
  r=c.post('/api/student/checkin',json={'code':'CP:'+qr['code']});assert r.status_code==200,r.text
  assert r.json()['duplicate']==False
  assert c.post('/api/student/checkin',json={'code':qr['code']}).json()['duplicate']==True
  summary=c.get('/api/student/attendance').json();assert summary['percentage']==100 and summary['total']==1
  notices=c.get('/api/student/notifications').json();assert any(x['kind']=='notes' for x in notices)
  assert c.post('/api/student/notifications/read',json={'key':notices[0]['key']}).status_code==200
  assert any(x['read'] for x in c.get('/api/student/notifications').json())
  pdf=c.get('/api/student/report/pdf');assert pdf.status_code==200 and pdf.content.startswith(b'%PDF')
  xlsx=c.get('/api/student/report/xlsx');assert xlsx.status_code==200;assert load_workbook(io.BytesIO(xlsx.content)).active.max_row==2
  assert c.post(f'/api/classes/{cid}/checkin/start',json={'duration':10}).status_code==403
  logout();login('unenrolled@example.com')
  assert c.get('/api/notes').json()==[];assert c.get('/api/student/timetable').json()==[]
  assert c.post('/api/student/checkin',json={'code':qr['code']}).status_code==403
  assert c.get('/api/student/attendance').json()['total']==0

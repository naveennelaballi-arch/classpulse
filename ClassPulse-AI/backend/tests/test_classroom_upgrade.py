from fastapi.testclient import TestClient
from app import main
from app.db.base import Base
from app.models import User
from datetime import date
from sqlalchemy import select
from app.db.session import SessionLocal,engine

def test_admin_and_classroom_workflow(monkeypatch):
 assert engine.dialect.name=='sqlite'
 Base.metadata.drop_all(engine)
 codes={}
 monkeypatch.setattr(main,'NAVEEN_ADMIN','naveen-demo@example.com')
 password='SyntheticAdminOnly123!'
 monkeypatch.setattr(main,'NAVEEN_HASH',main.PWD.hash(password))
 monkeypatch.setattr(main,'send_otp',lambda email,code,purpose:codes.__setitem__((email,purpose),code))
 with TestClient(main.app) as c:
  assert c.post('/api/auth/login',json={'email':'naveen-demo@example.com','password':'incorrect'}).status_code==401
  r=c.post('/api/auth/login',json={'email':'naveen-demo@example.com','password':password});assert r.status_code==200,r.text
  assert r.json()['next']=='dashboard'; assert r.json()['user']['role']=='admin'
  assert not codes
  assert c.get('/api/admin/dashboard').status_code==200
  assert c.post('/api/departments',json={'department_name':'Test Engineering'}).status_code==200
  d=c.get('/api/departments').json()[-1]['id']
  assert c.put(f'/api/departments/{d}',json={'department_name':'Engineering Demo'}).status_code==200
  assert c.post('/api/departments',json={'department_name':'Temporary Demo Dept'}).status_code==200
  empty=[x for x in c.get('/api/departments').json() if x['department_name']=='Temporary Demo Dept'][0]['id']
  assert c.delete(f'/api/departments/{empty}').status_code==200
  assert c.post('/api/auth/logout').status_code==200
  def register(email,role,i):
   r=c.post('/api/auth/register',json={'email':email,'name':role.title()+' Demo','role':role,'institution_id':i,'department_id':d,'password':'SyntheticPasswordOnly!'})
   assert r.status_code==200,r.text
   r=c.post('/api/auth/verify',json={'email':email,'code':codes[email,'register'],'purpose':'register'});assert r.status_code==200,r.text
   uid=r.json()['id'];assert c.post('/api/auth/logout').status_code==200
   return uid
  tid=register('teacher-v2@example.com','teacher','T-V2')
  sid=register('student-v2@example.com','student','S-V2')
  other=register('other-v2@example.com','student','O-V2')
  assert c.post('/api/auth/login',json={'email':'naveen-demo@example.com','password':password}).json()['next']=='dashboard'
  assert c.put(f'/api/admin/users/{other}',json={'role':'student','department_id':d}).status_code==200
  r=c.post('/api/classes',json={'name':'ML Demo','code':'ML100','teacher_id':tid,'department_id':d,'schedule':'Monday 10 AM'});assert r.status_code==200,r.text
  cid=r.json()['id']
  assert c.post(f'/api/classes/{cid}/enrollments',json={'student_id':sid}).status_code==200
  assert c.get(f'/api/classes/{cid}/enrollments').json()[0]['id']==sid
  assert c.put(f'/api/classes/{cid}',json={'name':'ML Demo updated','code':'ML100','teacher_id':tid,'department_id':d,'schedule':'Monday 11 AM'}).status_code==200
  assert c.put(f'/api/classes/{cid}/attendance',json={'student_id':sid,'date':str(date.today()),'status':'present'}).status_code==200
  assert c.delete(f'/api/classes/{cid}/enrollments/{sid}').status_code==409
  assert c.patch(f'/api/classes/{cid}',json={'active':False}).status_code==200
  assert c.patch(f'/api/classes/{cid}',json={'active':True}).status_code==200
  assert len(c.get('/api/admin/audit').json())>=7
  assert c.post('/api/auth/logout').status_code==200
  def login(email):
   r=c.post('/api/auth/login',json={'email':email,'password':'SyntheticPasswordOnly!'});assert r.status_code==200,r.text
   assert r.json()['next']=='otp'
   assert c.post('/api/auth/verify',json={'email':email,'code':codes[email,'login'],'purpose':'login'}).status_code==200
  login('teacher-v2@example.com')
  assert c.get('/api/classes').json()[0]['id']==cid
  assert c.put(f'/api/classes/{cid}/attendance',json={'student_id':sid,'date':str(date.today()),'status':'late'}).status_code==200
  assert c.get('/api/admin/users').status_code==403
  assert c.post('/api/auth/logout').status_code==200
  login('student-v2@example.com')
  assert c.get('/api/classes').json()[0]['id']==cid
  assert c.get(f'/api/classes/{cid}/attendance').json()[0]['status']=='late'
  assert c.get(f'/api/classes/{cid}/enrollments').status_code==403
  assert c.put(f'/api/classes/{cid}/attendance',json={'student_id':sid,'date':str(date.today()),'status':'present'}).status_code==403
  assert c.post('/api/auth/logout').status_code==200
  login('other-v2@example.com')
  assert c.get('/api/classes').json()==[]
  assert c.get(f'/api/classes/{cid}/attendance').status_code==403
  assert c.post('/api/auth/logout').status_code==200
  assert c.post('/api/auth/login',json={'email':'owner@example.com','password':''}).json()['next']=='otp'
  assert c.post('/api/auth/verify',json={'email':'owner@example.com','code':codes['owner@example.com','login'],'purpose':'login'}).status_code==200
  assert c.get('/api/admin/dashboard').status_code==200

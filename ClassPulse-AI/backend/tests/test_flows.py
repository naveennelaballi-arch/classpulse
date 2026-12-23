import os
os.environ['DEMO_MODE']='true'
os.environ['CLASS_PULSE_ADMIN_EMAIL']='owner@example.com'
from app.main import app
from app import main
from app.models import User
from app.db.session import SessionLocal,engine
from app.db.base import Base
from fastapi.testclient import TestClient
from sqlalchemy import select
import pytest
@pytest.fixture
def flow(monkeypatch):
 assert engine.dialect.name=="sqlite"
 Base.metadata.drop_all(engine)
 codes={}
 monkeypatch.setattr(main,'send_otp',lambda email,code,purpose:codes.__setitem__((email,purpose),code))
 with TestClient(app) as c:
  yield c,codes
def reg(c,codes,role,email,codeid):
 d=c.get('/api/departments').json()[0]['id']
 p={'email':email,'name':'Demo '+role,'password':'VeryStrongExamplePass!','role':role,'department_id':d,'institution_id':codeid}
 r=c.post('/api/auth/register',json=p);assert r.status_code==200,r.text
 assert c.get('/api/auth/me').status_code==401
 r=c.post('/api/auth/verify',json={'email':email,'purpose':'register','code':codes[email,'register']});assert r.status_code==200,r.text
 return r.json()
def test_full_flow(flow):
 c,codes=flow
 assert c.get('/api/health').json()['database']=='connected'
 assert c.get('/api/admin/users').status_code==401
 student=reg(c,codes,'student','student@example.com','D001')
 assert student['role']=='student'
 assert c.get('/api/student/dashboard').status_code==200
 assert c.get('/api/admin/dashboard').status_code==403
 assert c.get('/api/teacher/dashboard').status_code==403
 assert c.put('/api/users/profile',json={'name':'Updated Demo'}).json()['name']=='Updated Demo'
 assert c.post('/api/auth/logout').status_code==200
 assert c.get('/api/auth/me').status_code==401
 r=c.post('/api/auth/login',json={'email':'student@example.com','password':'VeryStrongExamplePass!'})
 assert r.status_code==200,r.text
 assert c.post('/api/auth/verify',json={'email':'student@example.com','purpose':'login','code':'000000' if codes['student@example.com','login']!='000000' else '111111'}).status_code==400
 assert c.post('/api/auth/verify',json={'email':'student@example.com','purpose':'login','code':codes['student@example.com','login']}).status_code==200
 assert c.post('/api/auth/verify',json={'email':'student@example.com','purpose':'login','code':codes['student@example.com','login']}).status_code==400
 assert c.post('/api/auth/logout').status_code==200
 teacher=reg(c,codes,'teacher','teacher@example.com','D002')
 assert c.get('/api/teacher/dashboard').json()['students']==1
 assert c.get('/api/admin/users').status_code==403
 assert c.post('/api/auth/logout').status_code==200
 assert c.post('/api/auth/login',json={'email':'owner@example.com','password':''}).status_code==200
 assert c.post('/api/auth/verify',json={'email':'owner@example.com','purpose':'login','code':codes['owner@example.com','login']}).status_code==200
 assert c.get('/api/admin/dashboard').json()['counts']['student']==1
 assert len(c.get('/api/admin/users').json())>=3
 assert c.post('/api/departments',json={'department_name':'Computer Science'}).status_code==200
 assert c.patch('/api/admin/users/'+str(student['id']),json={'active':False}).status_code==200
 assert c.patch('/api/admin/users/'+str(student['id']),json={'active':True}).status_code==200
 assert c.post('/api/auth/logout').status_code==200
 assert c.post('/api/auth/forgot',json={'email':'student@example.com'}).status_code==200
 assert c.post('/api/auth/verify',json={'email':'student@example.com','purpose':'reset','code':codes['student@example.com','reset'],'password':'NewStrongExamplePass!'}).status_code==200
 assert c.post('/api/auth/logout').status_code==200
 assert c.post('/api/auth/login',json={'email':'student@example.com','password':'VeryStrongExamplePass!'}).status_code==401
 assert c.post('/api/auth/register',json={'email':'bad@example.com','name':'Imposter','password':'VeryStrongExamplePass!','role':'admin','department_id':1,'institution_id':'D003'}).status_code==422

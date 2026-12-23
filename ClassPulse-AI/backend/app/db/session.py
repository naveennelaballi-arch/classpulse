import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool, NullPool
url=os.getenv('DATABASE_URL','sqlite+pysqlite:///./classpulse.db')
if os.getenv('VERCEL') and (not os.getenv('DATABASE_URL') or url.startswith('sqlite')):raise RuntimeError('Production PostgreSQL is required')
if url.startswith('postgres://'):url=url.replace('postgres://','postgresql+psycopg://',1)
elif url.startswith('postgresql://'):url=url.replace('postgresql://','postgresql+psycopg://',1)
kwargs={}
if url.startswith('sqlite'):
 kwargs['connect_args']={'check_same_thread':False}
 if ':memory:' in url: kwargs['poolclass']=StaticPool
else:
 kwargs={'poolclass':NullPool,'connect_args':{'prepare_threshold':None}}
engine=create_engine(url,pool_pre_ping=True,**kwargs)
SessionLocal=sessionmaker(bind=engine,expire_on_commit=False)
def get_db():
 with SessionLocal() as db: yield db

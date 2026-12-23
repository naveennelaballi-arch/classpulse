import os
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase
# Explicit hosted schema keeps every app table outside unrelated public schemas.
class Base(DeclarativeBase):
 metadata=MetaData(schema=os.getenv('DB_SCHEMA') or ('classpulse' if os.getenv('VERCEL') else None))

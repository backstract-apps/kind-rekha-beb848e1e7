

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-a78c10dfd44e43869ba3bb00d3ca73b1-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA2NTk4ODUsInAiOnsicm9hIjp7Im5zIjpbIjAxOWU5Nzk5LThjMDEtNzY2ZS1hODk1LWRhOTY4MWE5NzljMiJdfSwicnciOnsibnMiOlsiMDE5ZTk3OTktOGMwMS03NjZlLWE4OTUtZGE5NjgxYTk3OWMyIl19fSwicmlkIjoiNDdjMjA2MWQtM2EwYy00YTk5LWI4OTYtYTZkZDAxOGM0ZDAxIn0.DRh4YYHpFv_L7_97lWFrNcBpoVXVVCwkE7MDmHYBLaCdqnARvt3twdb2LWsQnzen6OMD25biRyYdNDGO5FZbDA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()


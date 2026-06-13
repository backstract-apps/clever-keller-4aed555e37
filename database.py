

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-42ccbb3173e5495eac49c5d62c8571fa-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEzNzE0NjIsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVjMjAzLTU3MDEtN2FlNi05YTljLTliOWEwNGE4MTc4NSJdfSwicnciOnsibnMiOlsiMDE5ZWMyMDMtNTcwMS03YWU2LTlhOWMtOWI5YTA0YTgxNzg1Il19fSwicmlkIjoiMzZkNTdiYzMtNmNlNS00NzFmLWEzM2MtMjg3M2QzYjVjZDJmIn0.VFfPxoSjJaSC2rLKwGNpqLnN0U9WnvyXP6DTMEYUno-AHesvqL4_fnTP2QhS6IbsD7A593--jmsLGeT1ahmVDw",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()


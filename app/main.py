from fastapi import FastAPI
from app.database import Base, engine
from app.routers import moderate, analytics

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Smart Content Moderator API")

app.include_router(moderate.router)
app.include_router(analytics.router)

@app.get("/")
def root():
    return {"message": "Smart Content Moderator API running"}

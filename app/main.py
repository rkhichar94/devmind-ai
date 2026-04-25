from fastapi import FastAPI
from app.api.routes import router

app = FastAPI(
    title="DevMind AI",
    description="AI-powered developer productivity agent — debug, explain, test, refactor.",
    version="1.0.0",
)

app.include_router(router)

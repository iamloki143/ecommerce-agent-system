
from fastapi import FastAPI

from backend.app.api.auth import router as auth_router


app = FastAPI(
    title="TechStore API",
    description="Autonomous E-Commerce Order Management System",
    version="1.0.0"
)


# Register authentication routes
app.include_router(auth_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to TechStore API",
        "status": "running"
    }

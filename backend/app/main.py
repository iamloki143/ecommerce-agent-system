
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path

# Authentication routes
from backend.app.api.auth import router as auth_router

# Category routes
from backend.app.api.categories import router as categories_router

# Product routes
from backend.app.api.products import router as products_router

# Inventory routes
from backend.app.api.inventory import router as inventory_router

# Cart routes
from backend.app.api import cart

# Order routes
from backend.app.api import orders

# Payment routes
from backend.app.api import payments

# Shipment routes
from backend.app.api import shipments

# Conversation and AI Agent routes
from backend.app.api.conversations import router as conversations_router

# Agent Logs routes
from backend.app.api.agent_logs import router as agent_logs_router

from contextlib import asynccontextmanager

from backend.app.rag.document_watcher import start_document_watcher

@asynccontextmanager
async def lifespan(app: FastAPI):

    # STARTUP: Start monitoring the knowledge base
    watcher = start_document_watcher()

    app.state.knowledge_base_watcher = watcher

    print("TechStore RAG document watcher is running.")

    try:
        yield

    finally:
        # SHUTDOWN: Stop monitoring the knowledge base
        watcher.stop()

        print("TechStore RAG document watcher has stopped.")


app = FastAPI(
    title="TechStore API",
    description="Autonomous E-Commerce Order Management System",
    version="1.0.0",
    lifespan=lifespan
)
# Serve locally stored product images
BASE_DIR = Path(__file__).resolve().parents[2]
UPLOADS_DIR = BASE_DIR / "uploads"

UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

app.mount(
    "/uploads",
    StaticFiles(directory=UPLOADS_DIR),
    name="uploads"
)

# Register authentication routes
app.include_router(auth_router)

# Register category routes
app.include_router(categories_router)

# Register product routes
app.include_router(products_router)

# Register inventory routes
app.include_router(inventory_router)

# Register cart routes
app.include_router(cart.router)

# Register order routes
app.include_router(orders.router)

# Register payment routes
app.include_router(payments.router)

# Register shipment routes
app.include_router(shipments.router)

# Register conversation routes
app.include_router(conversations_router)

# Register agent logs routes
app.include_router(agent_logs_router)


@app.get("/")
def root():
    return {
        "message": "Welcome to TechStore API",
        "status": "running"
    }

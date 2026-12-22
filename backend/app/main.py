# Initial setup for FastAPI application
from fastapi import FastAPI
#JWT Authentication and Authorization routes
from backend.app.api.auth import router as auth_router
#Category routes
from backend.app.api.categories import router as categories_router
# Product routes
from backend.app.api.products import router as products_router
# Inventory routes
from backend.app.api.inventory import router as inventory_router
#Cart routes
from backend.app.api import cart
#Checkout and Order routes
from backend.app.api import orders
#Payment routes
from backend.app.api import payments
#Shipment routes
from backend.app.api import shipments

app = FastAPI(
    title="TechStore API",
    description="Autonomous E-Commerce Order Management System",
    version="1.0.0"
)


# Register authentication routes
app.include_router(auth_router)

# Register categories routes
app.include_router(categories_router)

# Register products routes
app.include_router(products_router)

# Register inventory routes
app.include_router(inventory_router)

# Register cart routes
app.include_router(cart.router)

# Register orders routes
app.include_router(orders.router)

# Register payments routes
app.include_router(payments.router)

# Register shipments routes
app.include_router(shipments.router)

@app.get("/")
def root():
    return {
        "message": "Welcome to TechStore API",
        "status": "running"
    }


from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.session import get_db
from app.api.v1.router import api_router


# =====================================
# 1. CREATE FASTAPI APPLICATION
# =====================================

app = FastAPI(
    title="Smart Telemedicine API",
    description="Smart Telemedicine and Virtual Consultation Platform API",
    version="1.0.0"
)


# =====================================
# 2. CONNECT API ROUTERS
# =====================================

app.include_router(
    api_router,
    prefix="/api/v1"
)


# =====================================
# 3. ROOT ENDPOINT
# =====================================

@app.get("/")
async def home():
    return {
        "message": "Backend is running"
    }


# =====================================
# 4. DATABASE CONNECTION TEST
# =====================================

@app.get("/database-test")
async def database_test(
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(text("SELECT 1"))

    return {
        "message": "Database connected successfully",
        "result": result.scalar()
    }


# =====================================
# 5. HEALTH CHECK
# =====================================

@app.get("/health")
async def health_check():
    return {
        "status": "healthy"
    }

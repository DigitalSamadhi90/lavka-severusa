import logging
import os
from fastapi import FastAPI, Depends, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.database import get_db
from app.api.auth import router as auth_router
from app.api.admin import router as admin_router
from app.api.operator import router as operator_router
from app.api.admin_product import router as product_router
from app.api.admin_staff import router as staff_router
from app.api.admin_media import router as media_router
from app.api.admin_logs import router as logs_router
from app.api.admin_promo import router as promo_router
from app.api.admin_discount import router as discount_router
from app.api.deps import get_current_user
from app.models.user import User

# Настройка базового логгера
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("app.log", encoding="utf-8")
    ]
)
logger = logging.getLogger("main")

app = FastAPI(
    title="Лавка Северуса",
    description="Приложение приватного маркета (пекарня с доставкой)",
    version="2.0.0"
)

# Инициализация шаблонов (указываем путь к папке templates)
templates = Jinja2Templates(directory="app/templates")

# Создаем папку для статики, если её нет
if not os.path.exists("static/uploads"):
    os.makedirs("static/uploads")

# Монтируем статику
app.mount("/static", StaticFiles(directory="static"), name="static")

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение API-роутеров
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(operator_router)
app.include_router(product_router)
app.include_router(staff_router)
app.include_router(media_router)
app.include_router(logs_router)
app.include_router(promo_router)
app.include_router(discount_router)

# --- Фронтенд роуты (Этап 4) ---

@app.get("/", tags=["Frontend"])
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/cart", tags=["Frontend"])
async def cart(request: Request):
    return templates.TemplateResponse("cart.html", {"request": request})

@app.get("/profile", tags=["Frontend"])
async def profile(request: Request):
    return templates.TemplateResponse("profile.html", {"request": request})

# --- Инфраструктурные и Auth роуты ---

@app.get("/auth/me", tags=["Authentication"])
async def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "role": current_user.role.value,
        "is_active": current_user.is_active
    }

@app.get("/health", tags=["Infrastructure"], status_code=status.HTTP_200_OK)
async def health_check(db: AsyncSession = Depends(get_db)):
    health_status = {"status": "healthy", "database": "disconnected"}
    try:
        await db.execute(text("SELECT 1"))
        health_status["database"] = "connected"
    except Exception as e:
        logger.error(f"Health check failed (Database): {str(e)}")
        health_status["status"] = "unhealthy"
        health_status["error"] = str(e)
        
    return health_status
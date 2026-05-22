from app.routers.auth import router as auth_router
from app.routers.profiles import router as profiles_router
from app.routers.bazi import router as bazi_router
from app.routers.chat import router as chat_router

__all__ = ["auth_router", "profiles_router", "bazi_router", "chat_router"]
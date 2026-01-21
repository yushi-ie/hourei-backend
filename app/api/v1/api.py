from fastapi import APIRouter
from app.api.v1.endpoints import laws, discussions, news, system, auth, ai_chat

# APIルーターを集約します
api_router = APIRouter()

# 各機能のルーターを登録
api_router.include_router(laws.router)
api_router.include_router(laws.router_api)
api_router.include_router(discussions.router)
api_router.include_router(news.router)
api_router.include_router(news.router_alias)
api_router.include_router(system.router)
api_router.include_router(auth.router)
api_router.include_router(ai_chat.router, prefix="/api/ai", tags=["ai"])

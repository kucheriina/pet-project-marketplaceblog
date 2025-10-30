from fastapi import FastAPI
from fastapi.middleware import Middleware

from .core.settings import settings
from .middleware.auth import AuthMiddleware
from .api.users import router as users_router
from .api.articles import router as articles_router
from .api.categories import router as categories_router

middleware = []
if not settings.TESTING:
    middleware.append(Middleware(AuthMiddleware))


app = FastAPI(
    title="Marketplace blog API",
    version="0.1.0",
    middleware=middleware
)

app.include_router(users_router)
app.include_router(articles_router)
app.include_router(categories_router)

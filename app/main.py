import logging
from pathlib import Path
from fastapi import FastAPI, Request, status, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from .settings import settings
from .database import Base, engine
from .routers.auth_router import router as auth_router
from .routers.prediction_router import router as prediction_router
from .routers.admin_router import router as admin_router
from .routers.metrics_router import router as metrics_router
from .routers.health_router import router as health_router

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"
REACT_DIR = STATIC_DIR / "react"

def _react_index() -> Path:
    idx = REACT_DIR / "index.html"
    if not idx.exists():
        raise HTTPException(status_code=404, detail="Frontend build not found. Run `npm run build` in frontend-react.")
    return idx

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO))
logger = logging.getLogger(__name__)

app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR), html=False), name="static")

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(prediction_router)
app.include_router(admin_router)
app.include_router(metrics_router)

@app.on_event("startup")
def on_startup():
    logger.info("Creating DB tables if not exist.")
    Base.metadata.create_all(bind=engine)

@app.get("/")
def index():
    return FileResponse(_react_index())

@app.get("/{full_path:path}")
def spa_fallback(full_path: str):
    return FileResponse(_react_index())

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        content={"detail": exc.errors(), "body": exc.body})

@app.exception_handler(ValidationError)
async def pydantic_validation_exception_handler(request: Request, exc: ValidationError):
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        content={"detail": exc.errors()})

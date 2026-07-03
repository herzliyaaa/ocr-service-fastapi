from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.database import init_database
from app.routers.assignment import router as assignment_router
from app.routers.bills import router as bills_router
from app.routers.guest import router as guest_router
from app.routers.scan import router as scan_router
from app.routers.password import router as password_router
from app.routers.payee import router as payee_router
from app.routers.transaction import router as transaction_router
from app.services.bill_service import sync_bills_from_scans
from app.services.bill_service import backfill_bill_statuses
from app.services.scan_service import list_scans


def create_app() -> FastAPI:
    app = FastAPI(title=settings.app_name)

    app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      # Allows all origins
    allow_credentials=False,  # Must be False if allow_origins=["*"]
    allow_methods=["*"],      # Allows all methods
    allow_headers=["*"],      # Allows all headers
)
    @app.on_event("startup")
    def startup_event():
        init_database()
        backfill_bill_statuses()
        sync_bills_from_scans(list_scans())

    @app.get("/health", tags=["health"])
    def health_check():
        return {"status": "ok"}

    if settings.ocr_enabled:
        from app.routers.ocr import router as ocr_router

        app.include_router(ocr_router)
    app.include_router(scan_router)
    app.include_router(bills_router)
    app.include_router(guest_router)
    app.include_router(transaction_router)
    app.include_router(payee_router)
    app.include_router(assignment_router)
    app.include_router(password_router)
    return app


app = create_app()
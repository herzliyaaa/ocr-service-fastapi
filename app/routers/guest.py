from fastapi import APIRouter

from app.schemas.guest import GuestSummaryResponse
from app.services.guest_service import get_guest_summary


router = APIRouter(prefix="/guests", tags=["guests"])


@router.get("/{guest_name}/summary", response_model=GuestSummaryResponse)
def read_guest_summary(guest_name: str):
    return get_guest_summary(guest_name)
from fastapi import APIRouter, HTTPException, status

from app.schemas.scan import OCRResultPayload, ScanSaveResponse, ScanSummaryResponse
from app.services.scan_service import get_scan, list_scans, save_ocr_result, summarize_scan


router = APIRouter(prefix="/scans", tags=["scans"])


@router.get("")
def read_scans():
    return list_scans()


@router.get("/{scan_id}")
def read_scan(scan_id: str):
    scan = get_scan(scan_id)
    if scan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan not found")
    return scan


@router.get("/{scan_id}/summary", response_model=ScanSummaryResponse)
def read_scan_summary(scan_id: str):
    summary = summarize_scan(scan_id)
    if summary is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Scan not found")
    return summary


@router.post("/save", response_model=ScanSaveResponse, status_code=status.HTTP_201_CREATED)
def save_scan(payload: OCRResultPayload):
    return save_ocr_result(payload.model_dump())
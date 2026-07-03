from fastapi import APIRouter, File, UploadFile

from app.services.ocr_service import ocr_service
from app.services.parser import parse_rows
from app.utils.helpers import group_rows


router = APIRouter(prefix="/ocr", tags=["ocr"])


@router.post("")
async def run_ocr(file: UploadFile = File(...)):
    image_bytes = await file.read()
    result = ocr_service.predict(image_bytes)

    texts = result[0]["rec_texts"]
    boxes = result[0]["rec_boxes"]

    rows = group_rows(boxes, texts)
    parsed = parse_rows(rows)

    return {"parsed": parsed, "raw": texts}
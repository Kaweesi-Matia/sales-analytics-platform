from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.dashboard import UploadResultOut
from app.services.csv_processor import process_csv

router = APIRouter(prefix="/upload", tags=["upload"])


@router.post("/csv", response_model=UploadResultOut)
async def upload_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a .csv file")

    contents = await file.read()
    rows_received, rows_inserted, rows_skipped, errors = process_csv(contents, db, current_user.id)

    return UploadResultOut(
        rows_received=rows_received,
        rows_inserted=rows_inserted,
        rows_skipped=rows_skipped,
        errors=errors[:20],  # cap so a huge bad file doesn't flood the response
    )

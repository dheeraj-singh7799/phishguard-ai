import csv
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.api.deps import ContainerDep, require_api_key
from app.services.registry import ModelsUnavailableError
from app.services.sms_batch import MAX_CSV_BYTES, evaluate_sms_csv


router = APIRouter(prefix="/api", dependencies=[Depends(require_api_key)])


@router.post("/analyze/sms-batch")
def analyze_sms_batch(
    container: ContainerDep, file: Annotated[UploadFile, File()],
) -> dict:
    try:
        content = file.file.read(MAX_CSV_BYTES + 1)
    finally:
        file.file.close()
    if len(content) > MAX_CSV_BYTES:
        raise HTTPException(413, "The SMS CSV must be 5 MB or smaller.")
    try:
        return evaluate_sms_csv(content, container.registry.require_message())
    except (ValueError, csv.Error) as error:
        raise HTTPException(422, str(error)) from error
    except ModelsUnavailableError as error:
        raise HTTPException(503, str(error)) from error

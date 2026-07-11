import logging
import os
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.deps import get_current_user, get_db
from app.models.document import Document
from app.models.user import User
from app.services.ai.qa_service import build_vector_store
from app.services.ingestion.ingest import extract_text

router = APIRouter(tags=["documents"])

logger = logging.getLogger(__name__)


@router.get("/")
def list_documents(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    documents = db.query(Document).filter(Document.organization_id == current_user.organization_id).all()
    return [{"id": doc.id, "filename": doc.filename, "organization_id": doc.organization_id} for doc in documents]


@router.post("/upload")
async def upload_document(
    file: UploadFile,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not file:
        raise HTTPException(status_code=400, detail="No file provided")

    filename = file.filename or "upload.bin"
    safe_name = Path(filename).name
    lower_name = safe_name.lower()
    allowed_types = {"application/pdf": ".pdf", "text/plain": ".txt"}
    if file.content_type not in allowed_types and not lower_name.endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Only PDF and TXT files are allowed")

    os.makedirs(settings.temp_dir, exist_ok=True)
    path = os.path.join(settings.temp_dir, safe_name)

    try:
        content = await file.read()
        if not content:
            raise HTTPException(status_code=400, detail="Empty file provided")
        with open(path, "wb") as handle:
            handle.write(content)
    except HTTPException:
        raise
    except Exception as exc:
        logger.error("Failed to save file %s: %s", safe_name, exc)
        raise HTTPException(status_code=500, detail="Failed to save uploaded file") from exc

    try:
        document = Document(filename=safe_name, organization_id=current_user.organization_id)
        db.add(document)
        db.commit()
        db.refresh(document)
    except Exception as exc:
        logger.error("Failed to save document metadata for %s: %s", safe_name, exc)
        try:
            os.remove(path)
        except OSError:
            pass
        raise HTTPException(status_code=500, detail="Failed to save document metadata") from exc

    indexing_success = False
    try:
        text = extract_text(path)
        build_vector_store([text], current_user.organization_id, sources=[safe_name])
        indexing_success = True
    except Exception as exc:
        logger.warning("Vector store building failed for %s: %s", safe_name, exc)

    try:
        os.remove(path)
    except OSError as exc:
        logger.warning("Failed to clean up temp file %s: %s", path, exc)

    return {
        "message": "File uploaded successfully",
        "filename": safe_name,
        "indexed": indexing_success,
        "document_id": document.id,
    }


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    document = (
        db.query(Document)
        .filter(Document.id == document_id, Document.organization_id == current_user.organization_id)
        .first()
    )
    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    db.delete(document)
    db.commit()
    return {"message": "Document deleted successfully", "document_id": document_id}

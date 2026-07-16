from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app import models, schemas, auth, storage
from app.database import get_db
from app.routers.tasks import _get_owned_task

router = APIRouter(prefix="/tasks", tags=["Upload de Arquivos"])


@router.post("/{task_id}/attachments", response_model=schemas.AttachmentOut, status_code=201)
def upload_attachment(
    task_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    task = _get_owned_task(task_id, db, current_user)

    meta = storage.save_file(file, task_id=task.id)

    attachment = models.Attachment(
        file_name=file.filename,
        storage_backend=meta["storage_backend"],
        storage_path=meta["storage_path"],
        content_type=file.content_type,
        task_id=task.id,
    )
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment


@router.get("/{task_id}/attachments/{attachment_id}/download-url")
def get_attachment_download_url(
    task_id: str,
    attachment_id: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user),
):
    task = _get_owned_task(task_id, db, current_user)
    attachment = next((a for a in task.attachments if a.id == attachment_id), None)
    if not attachment:
        raise HTTPException(status_code=404, detail="Anexo não encontrado")

    url = storage.get_download_url(attachment.storage_backend, attachment.storage_path)
    return {"download_url": url}

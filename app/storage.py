"""
Camada de armazenamento de arquivos.

Objetivo do projeto: "aplicações modernas desacoplam armazenamento dos
servidores de aplicação". Por isso o upload nunca escreve no disco do
container em produção -- ele vai para o S3. Em desenvolvimento local
(sem AWS Academy configurado), cai para disco local automaticamente.
"""
import os
import uuid
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import HTTPException, UploadFile

from app.config import settings


def _s3_client():
    return boto3.client(
        "s3",
        region_name=settings.AWS_REGION,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID or None,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY or None,
        aws_session_token=settings.AWS_SESSION_TOKEN or None,
    )


def save_file(file: UploadFile, task_id: str) -> dict:
    """Salva o arquivo no backend configurado e devolve os metadados."""
    ext = Path(file.filename).suffix
    unique_name = f"{task_id}/{uuid.uuid4()}{ext}"

    if settings.STORAGE_BACKEND == "s3":
        try:
            client = _s3_client()
            client.upload_fileobj(
                file.file,
                settings.AWS_S3_BUCKET,
                unique_name,
                ExtraArgs={"ContentType": file.content_type or "application/octet-stream"},
            )
        except (BotoCoreError, ClientError) as exc:
            raise HTTPException(status_code=502, detail=f"Falha ao enviar para o S3: {exc}")

        return {
            "storage_backend": "s3",
            "storage_path": unique_name,  # key dentro do bucket
        }

    # --- fallback local (desenvolvimento) ---
    base_dir = Path(settings.LOCAL_UPLOAD_DIR)
    dest_dir = base_dir / task_id
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest_path = dest_dir / f"{uuid.uuid4()}{ext}"

    with open(dest_path, "wb") as out:
        content = file.file.read()
        out.write(content)

    return {
        "storage_backend": "local",
        "storage_path": str(dest_path),
    }


def get_download_url(storage_backend: str, storage_path: str) -> str:
    """Gera uma URL para baixar o arquivo (pré-assinada no caso do S3)."""
    if storage_backend == "s3":
        client = _s3_client()
        try:
            return client.generate_presigned_url(
                "get_object",
                Params={"Bucket": settings.AWS_S3_BUCKET, "Key": storage_path},
                ExpiresIn=3600,
            )
        except (BotoCoreError, ClientError) as exc:
            raise HTTPException(status_code=502, detail=f"Falha ao gerar URL do S3: {exc}")

    # local: devolve caminho relativo servido pela própria API (ver main.py)
    return f"/files/local/{storage_path}"

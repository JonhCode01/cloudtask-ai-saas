import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship

from app.database import Base


def gen_uuid() -> str:
    return str(uuid.uuid4())


class TaskStatus(str, enum.Enum):
    pendente = "pendente"
    em_andamento = "em_andamento"
    concluida = "concluida"


class TaskPriority(str, enum.Enum):
    baixa = "baixa"
    media = "media"
    alta = "alta"


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    tasks = relationship("Task", back_populates="owner", cascade="all, delete-orphan")


class Task(Base):
    __tablename__ = "tasks"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.pendente, nullable=False)
    priority = Column(Enum(TaskPriority), default=TaskPriority.media, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    owner = relationship("User", back_populates="tasks")

    attachments = relationship("Attachment", back_populates="task", cascade="all, delete-orphan")


class Attachment(Base):
    __tablename__ = "attachments"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    file_name = Column(String(255), nullable=False)
    storage_backend = Column(String(20), nullable=False)  # "local" ou "s3"
    storage_path = Column(String(500), nullable=False)    # caminho local ou key no S3
    content_type = Column(String(120), nullable=True)
    size_bytes = Column(String(20), nullable=True)
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    task_id = Column(String(36), ForeignKey("tasks.id"), nullable=False)
    task = relationship("Task", back_populates="attachments")

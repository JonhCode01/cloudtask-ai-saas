from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import Base, engine
from app.routers import users, tasks, uploads

# Cria as tabelas automaticamente (suficiente para um mini SaaS de projeto
# acadêmico; em um sistema real usaríamos Alembic para migrations).
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="Mini SaaS cloud-native para gerenciamento de tarefas — "
    "projeto integrador de Computação em Nuvem.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve arquivos locais quando STORAGE_BACKEND=local (apenas para dev/demo).
if settings.STORAGE_BACKEND == "local":
    app.mount(f"/files/local/{settings.LOCAL_UPLOAD_DIR}", StaticFiles(directory=settings.LOCAL_UPLOAD_DIR), name="local-files")

app.include_router(users.router)
app.include_router(tasks.router)
app.include_router(uploads.router)


@app.get("/health", tags=["Infra"])
def health_check():
    """Usado pelo Kubernetes (liveness/readiness probes) e AWS Load Balancer."""
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.ENV}


@app.get("/", tags=["Infra"])
def root():
    return {"message": "CloudTask AI SaaS API. Acesse /docs para a documentação interativa."}

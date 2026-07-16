# CloudTask AI SaaS

Mini SaaS cloud-native para gerenciamento de tarefas, desenvolvido como projeto
integrador da disciplina de **Computação em Nuvem**.

API REST construída em **Python + FastAPI**, containerizada com **Docker**,
orquestrada em **Kubernetes (EKS)**, com persistência em **PostgreSQL (RDS)**
e armazenamento de arquivos em **Amazon S3**.

## Funcionalidades

- Cadastro de usuários e login com autenticação via **JWT**
- CRUD completo de tarefas (criar, listar, editar, excluir)
- Status (`pendente`, `em_andamento`, `concluida`) e prioridade (`baixa`, `media`, `alta`)
- Upload de arquivos anexados a uma tarefa (local em dev, S3 em produção)
- Persistência em banco relacional (PostgreSQL / AWS RDS)
- Documentação interativa automática (Swagger) em `/docs`

## Arquitetura

```
Usuário/Internet
      │
      ▼
Load Balancer (AWS)
      │
      ▼
Kubernetes / EKS ──► Pods (containers FastAPI, 2+ réplicas)
      │                     │
      ▼                     ▼
RDS PostgreSQL        S3 (uploads)
(dados das tarefas)   (arquivos anexados)
      │
      ▼
IAM + Security Groups (controle de acesso e segurança)
```

| Camada | Problema que resolve |
|---|---|
| DNS | Encontrar servidores |
| Load Balancer | Distribuir acessos entre os Pods |
| Kubernetes (EKS) | Escalar e recuperar a aplicação automaticamente |
| RDS (PostgreSQL) | Persistir os dados das tarefas e usuários |
| S3 | Armazenar os arquivos enviados nas tarefas |
| IAM | Controlar acesso e permissões dos serviços AWS |

## Stack técnica

- **Backend:** Python 3.12 + FastAPI + SQLAlchemy
- **Autenticação:** JWT (python-jose) + bcrypt
- **Banco de dados:** PostgreSQL (local via Docker ou AWS RDS)
- **Armazenamento:** Amazon S3 (boto3), com fallback para disco local em dev
- **Containers:** Docker
- **Orquestração:** Kubernetes / Amazon EKS
- **Versionamento:** GitHub

## Estrutura do projeto

```
cloudtask-ai-saas/
├── app/
│   ├── main.py          # ponto de entrada da aplicação FastAPI
│   ├── config.py         # configurações via variáveis de ambiente
│   ├── database.py       # engine/sessão do SQLAlchemy
│   ├── models.py         # modelos: User, Task, Attachment
│   ├── schemas.py        # schemas Pydantic (validação de entrada/saída)
│   ├── auth.py            # hashing de senha e JWT
│   ├── storage.py         # abstração de upload: local ou S3
│   └── routers/
│       ├── users.py       # /auth/register, /auth/login, /users/me
│       ├── tasks.py       # CRUD de tarefas
│       └── uploads.py     # upload/download de anexos
├── k8s/                    # manifests do Kubernetes
├── Dockerfile
├── docker-compose.yml       # ambiente local (API + PostgreSQL)
├── requirements.txt
├── .env.example
└── README.md
```

## 1. Rodando localmente com Docker (recomendado)

Pré-requisitos: Docker e Docker Compose instalados.

```bash
cp .env.example .env
# edite o .env se quiser (os defaults já funcionam localmente)

docker compose up --build
```

A API estará disponível em `http://localhost:8000`.
Documentação interativa: `http://localhost:8000/docs`.

## 2. Rodando sem Docker (ambiente Python local)

```bash
python3 -m venv venv
source venv/bin/activate           # Windows: venv\Scripts\activate
pip install -r requirements.txt

# suba um Postgres local ou aponte DATABASE_URL para um banco existente
export DATABASE_URL="postgresql+psycopg2://cloudtask:cloudtask@localhost:5432/cloudtask"
export SECRET_KEY="uma-chave-secreta"
export STORAGE_BACKEND="local"

uvicorn app.main:app --reload
```

## 3. Testando a API

Com o servidor no ar, um fluxo completo:

```bash
# 1. Registrar usuário
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Maria Silva","email":"maria@example.com","password":"senha123"}'

# 2. Login (obtém o token JWT)
curl -X POST http://localhost:8000/auth/login \
  -d "username=maria@example.com&password=senha123"

# 3. Criar tarefa (troque SEU_TOKEN pelo access_token retornado acima)
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer SEU_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"Configurar EKS","priority":"alta"}'

# 4. Upload de arquivo na tarefa (troque TASK_ID)
curl -X POST http://localhost:8000/tasks/TASK_ID/attachments \
  -H "Authorization: Bearer SEU_TOKEN" \
  -F "file=@caminho/do/arquivo.pdf"
```

Ou use a interface gráfica em `/docs` (Swagger UI), clicando em **Authorize**
com o token retornado no login.

## 4. Implantando na AWS Academy

### 4.1. Banco de dados (RDS)

1. No AWS Academy Learner Lab, crie uma instância **RDS PostgreSQL** (classe
   `db.t3.micro`, free tier).
2. Anote o **endpoint**, usuário e senha.
3. Atualize `DATABASE_URL` no `.env` (ou no Secret do Kubernetes):
   ```
   postgresql+psycopg2://usuario:senha@seu-endpoint.rds.amazonaws.com:5432/cloudtask
   ```

### 4.2. Armazenamento (S3)

1. Crie um bucket S3 (ex.: `cloudtask-ai-saas-uploads`).
2. Configure `STORAGE_BACKEND=s3` e `AWS_S3_BUCKET` com o nome do bucket.
3. Copie as credenciais temporárias do painel **AWS Details** do Learner Lab
   (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_SESSION_TOKEN`) — o
   AWS Academy usa credenciais temporárias, então o `AWS_SESSION_TOKEN` é
   obrigatório.

### 4.3. Build e push da imagem Docker

```bash
docker build -t cloudtask-api:latest .

# publique em um registry acessível pelo cluster (ex.: Docker Hub ou ECR)
docker tag cloudtask-api:latest SEU_USUARIO/cloudtask-api:latest
docker push SEU_USUARIO/cloudtask-api:latest
```

### 4.4. Deploy no Kubernetes / EKS

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml

# crie o Secret real (NÃO faça commit de credenciais no git)
kubectl create secret generic cloudtask-secrets -n cloudtask \
  --from-literal=DATABASE_URL="postgresql+psycopg2://usuario:senha@seu-endpoint.rds.amazonaws.com:5432/cloudtask" \
  --from-literal=SECRET_KEY="uma-string-aleatoria-longa" \
  --from-literal=AWS_ACCESS_KEY_ID="..." \
  --from-literal=AWS_SECRET_ACCESS_KEY="..." \
  --from-literal=AWS_SESSION_TOKEN="..."

# edite k8s/deployment.yaml trocando "SEU_USUARIO/cloudtask-api:latest"
# pela imagem que você publicou

kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml

# acompanhe o provisionamento do Load Balancer
kubectl get service cloudtask-api-service -n cloudtask --watch
```

Quando o `EXTERNAL-IP` do serviço estiver disponível, a API estará acessível
publicamente em `http://EXTERNAL-IP/docs`.

### 4.5. Verificando o cluster

```bash
kubectl get pods -n cloudtask
kubectl logs -f deployment/cloudtask-api -n cloudtask
kubectl get hpa -n cloudtask   # ver o auto scaling configurado
```

## 5. GitHub

```bash
git init
git add .
git commit -m "CloudTask AI SaaS - projeto de Computação em Nuvem"
git branch -M main
git remote add origin https://github.com/SEU_USUARIO/cloudtask-ai-saas.git
git push -u origin main
```

> O `.gitignore` já impede que `.env`, o banco local e uploads locais sejam
> versionados. **Nunca** faça commit de credenciais reais da AWS.

## 6. Relatório final (entregável)

O relatório PDF final deve conter capturas de tela mostrando:

- Aplicação funcionando (`/docs` ou chamadas via curl/Postman)
- Deploy em nuvem (console AWS: RDS, S3, EKS)
- Containers Docker (`docker ps`, imagem publicada)
- Kubernetes funcionando (`kubectl get pods`, `kubectl get service`)
- Link do repositório no GitHub

## Conceitos da disciplina aplicados

SaaS · Elasticidade · Escalabilidade (HPA) · Alta disponibilidade (múltiplas
réplicas + Load Balancer) · Containers · Kubernetes/EKS · Segurança cloud
(IAM, Secrets, JWT) · Custos cloud (free tier) · Backup automatizado (RDS) ·
Data Lake/S3.

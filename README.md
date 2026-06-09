# Fleetly

Fleet Management SaaS — Python (FastAPI) + Next.js 15

## Pornire rapidă

### Cerințe
- Docker + Docker Compose
- Node.js 20+ (pentru frontend în development local)
- Make (opțional, pentru comenzi scurte)

### 1. Configurare environment
```bash
cp .env.example .env
# Editează .env cu parolele tale
```

### 2. Pornire servicii
```bash
make dev
# sau direct:
docker compose up --build
```

### 3. Rulare migrații
```bash
make migrate
```

### Servicii disponibile după pornire
| Serviciu | URL |
|----------|-----|
| Backend API | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| Frontend | http://localhost:3000 |
| RabbitMQ Management | http://localhost:15672 |

## Structură proiect
```
fleetly/
├── backend/          # FastAPI + Python
├── frontend/         # Next.js 15
├── infra/            # Kubernetes / IaC (viitor)
├── docker-compose.yml
├── Makefile
└── plan.md
```

## Comenzi utile
```bash
make dev            # pornește tot
make test           # rulează testele backend
make migrate        # aplică migrațiile
make migrate-create MSG="descriere"  # migrație nouă
make lint           # verifică codul
make logs-backend   # loguri backend
```

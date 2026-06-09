# Deployment Guide — Fleetly

## Cerințe server
- Ubuntu 22.04 LTS sau mai nou
- Minim 2 vCPU, 4 GB RAM, 40 GB SSD
- IP fix și DNS configurat pentru domeniu

## Pași pentru primul deploy

### 1. Pregătire server
```bash
# Pe server, ca root:
curl -fsSL https://raw.githubusercontent.com/YOUR_ORG/fleetly/main/infra/setup_server.sh | bash
```

### 2. Copiere fișiere pe server
```bash
# De pe mașina locală:
scp docker-compose.prod.yml deploy@SERVER:/opt/fleetly/
scp infra/Caddyfile deploy@SERVER:/opt/fleetly/infra/
scp infra/backup_postgres.sh deploy@SERVER:/opt/fleetly/infra/
scp .env.example deploy@SERVER:/opt/fleetly/.env
```

### 3. Configurare .env pe server
```bash
ssh deploy@SERVER
cd /opt/fleetly
nano .env  # completează toate valorile CHANGE_ME
```

**Variabile obligatorii de schimbat:**
```
APP_SECRET_KEY=         # openssl rand -hex 32
JWT_SECRET_KEY=         # openssl rand -hex 32
POSTGRES_PASSWORD=      # parolă puternică
REDIS_PASSWORD=         # parolă puternică
RABBITMQ_PASSWORD=      # parolă puternică
FRONTEND_URL=           # https://fleetly.ro
GITHUB_REPOSITORY=      # org/fleetly (pentru imagini GHCR)
```

### 4. GitHub Actions Secrets
Adaugă în Settings → Secrets and variables → Actions:

| Secret | Valoare |
|--------|---------|
| `PROD_HOST` | IP-ul serverului |
| `PROD_USER` | `deploy` |
| `PROD_SSH_KEY` | Cheia SSH privată |

### 5. Editare Caddyfile
```bash
nano /opt/fleetly/infra/Caddyfile
# Înlocuiește fleetly.ro cu domeniul tău real
```

### 6. Primul deploy manual
```bash
cd /opt/fleetly

# Login la GHCR (pentru a trage imaginile)
echo YOUR_GITHUB_TOKEN | docker login ghcr.io -u YOUR_GITHUB_USER --password-stdin

# Pull + start
IMAGE_TAG=latest docker compose -f docker-compose.prod.yml up -d

# Rulare migrații
docker compose -f docker-compose.prod.yml exec backend alembic upgrade head
```

### 7. Verificare
```bash
curl https://fleetly.ro/api/v1/health
# Trebuie să returneze: {"status":"ok",...}
```

## Deploy automat (după setup inițial)
Orice push pe `main` declanșează automat:
1. Teste backend
2. Build imagini Docker (GHCR)
3. Deploy pe server via SSH
4. Rulare migrații
5. Health check

## Rollback
```bash
# Pe server:
cd /opt/fleetly
IMAGE_TAG=SHA_ANTERIOR docker compose -f docker-compose.prod.yml up -d
```

## Backup manual
```bash
docker compose -f docker-compose.prod.yml exec backup /backup_postgres.sh
```

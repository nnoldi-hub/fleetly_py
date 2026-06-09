# Fleetly — Plan de Dezvoltare

**Stack:** Python (FastAPI) · PostgreSQL · Redis · Celery · Next.js 15 · Docker  
**Model:** SaaS multi-tenant · Abonamente lunare

---

## Cum urmărești progresul

- `[ ]` — de făcut
- `[x]` — terminat
- `[~]` — în lucru

---

## Etapa 0 — Fundație & Setup (Săptămâna 1)

**Obiectiv:** mediu de lucru funcțional, repo structurat, baze de date pornite.

### Infrastructură locală
- [ ] Creare repo Git cu structura monorepo (`/backend`, `/frontend`, `/infra`)
- [ ] `docker-compose.yml` cu: PostgreSQL, Redis, RabbitMQ
- [ ] Variabile de mediu `.env` cu template `.env.example`
- [ ] Makefile cu comenzi: `make dev`, `make test`, `make migrate`

### Backend — schelet
- [ ] Proiect FastAPI inițial cu `pyproject.toml` (poetry sau uv)
- [ ] Structura de foldere:
  ```
  backend/
  ├── app/
  │   ├── api/v1/
  │   ├── core/          # config, security, dependencies
  │   ├── models/        # SQLAlchemy models
  │   ├── schemas/       # Pydantic v2 schemas
  │   ├── services/      # business logic
  │   └── main.py
  ├── migrations/        # Alembic
  └── tests/
  ```
- [ ] Configurare Alembic + migrație inițială
- [ ] Health check endpoint `GET /api/v1/health`
- [ ] Logging structurat (structlog sau standard logging cu JSON formatter)

### Frontend — schelet
- [ ] Proiect Next.js 15 cu App Router, Tailwind CSS, TypeScript
- [ ] Structura de foldere:
  ```
  frontend/
  ├── app/
  ├── components/ui/
  ├── lib/              # api client, utils
  └── hooks/
  ```
- [ ] Pagină placeholder `/dashboard`

**Criteriu de done:** `make dev` pornește toate serviciile, `/health` returnează 200, frontend-ul se încarcă pe `localhost:3000`.

---

## Etapa 1 — Autentificare & Multi-tenant (Săptămânile 2–3)

**Obiectiv:** utilizatorii se pot înregistra, autentifica, aparțin unei companii izolate.

### Backend
- [ ] Model `Company` (tenant) + model `User` cu `company_id`
- [ ] Migrație baze de date pentru `companies` și `users`
- [ ] `POST /auth/register` — înregistrare companie + admin
- [ ] `POST /auth/login` — returnează JWT access token (15 min) + refresh token (7 zile)
- [ ] `POST /auth/refresh` — reînnoire token
- [ ] `POST /auth/logout` — invalidare refresh token (Redis blacklist)
- [ ] Middleware de autentificare — injectează `current_user` și `current_company`
- [ ] Role-based access: `admin`, `manager`, `driver` (decorator `require_role`)
- [ ] Rate limiting pe `/auth/*` (Redis + slowapi): max 5 req/min per IP
- [ ] Row-level isolation: toate query-urile filtrează automat după `company_id`
- [ ] Teste: register, login, token refresh, acces cross-tenant blocat

### Frontend
- [ ] Pagini `/login` și `/register` (form cu validare client-side)
- [ ] Integrare API auth cu cookie httpOnly pentru refresh token
- [ ] Middleware Next.js pentru rute protejate → redirect la `/login`
- [ ] Context `useAuth()` cu user + company curent
- [ ] Layout autentificat cu sidebar

**Criteriu de done:** un utilizator se poate înregistra, loga, iar datele sale sunt complet izolate de altă companie.

---

## Etapa 2 — Modulul Vehicule (Săptămânile 4–5)

**Obiectiv:** CRUD complet pentru vehicule, vizibil în UI.

### Backend
- [ ] Model `Vehicle`: număr înmatriculare, marcă, model, an, km actuali, status, `company_id`
- [ ] Migrație
- [ ] `GET /vehicles` — listă paginată + filtrare (status, marcă)
- [ ] `GET /vehicles/{id}` — detalii vehicul
- [ ] `POST /vehicles` — creare (admin/manager)
- [ ] `PUT /vehicles/{id}` — editare
- [ ] `DELETE /vehicles/{id}` — soft delete (câmp `deleted_at`)
- [ ] Validări Pydantic: număr înmatriculare unic per companie, an valid
- [ ] Teste CRUD + permisiuni

### Frontend
- [ ] Pagină `/dashboard/vehicles` — tabel cu vehicule, filtre, paginare
- [ ] Modal/pagină `Vehicul nou`
- [ ] Pagină `/dashboard/vehicles/[id]` — detalii vehicul
- [ ] Status badge colorat (activ, în reparație, retras)
- [ ] Căutare după număr sau marcă

**Criteriu de done:** un manager poate adăuga, edita și vedea vehiculele companiei sale.

---

## Etapa 3 — Modulul Șoferi (Săptămâna 6)

**Obiectiv:** gestionare șoferi, asociere la vehicule.

### Backend
- [ ] Model `Driver`: nume, CNP (criptat), telefon, email, permis categorie + expirare, `company_id`
- [ ] `GET/POST/PUT/DELETE /drivers` — CRUD complet
- [ ] Asociere șofer–vehicul (câmp `assigned_vehicle_id` sau tabel pivot)
- [ ] Alertă dacă permisul expiră în < 30 zile (query la list)
- [ ] Criptare câmp CNP (Fernet sau AES-256)
- [ ] Teste + validare expirare permis

### Frontend
- [ ] Pagină `/dashboard/drivers` — tabel șoferi
- [ ] Modal adăugare/editare șofer
- [ ] Badge "Permis expirat" / "Expiră curând"
- [ ] Asociere vehicul din interfață

**Criteriu de done:** șoferii pot fi adăugați și asociați la vehicule, permisele expirate sunt vizibile.

---

## Etapa 4 — Documente & Notificări de Expirare (Săptămânile 7–8)

**Obiectiv:** upload documente, notificări automate la expirare (ITP, RCA, CASCO, permise).

### Backend
- [ ] Model `Document`: tip, vehicul/șofer FK, dată expirare, fișier path, `company_id`
- [ ] Upload fișiere (S3 sau MinIO local) — endpoint `POST /documents/upload`
- [ ] `GET /documents` filtrat după entitate (vehicul sau șofer)
- [ ] Worker Celery: job zilnic care verifică expirările (30, 14, 7, 1 zile înainte)
- [ ] Serviciu email (SendGrid sau SMTP): template HTML pentru notificări
- [ ] Stocare notificări în DB + marcare "citit"
- [ ] Teste: upload, job expirare, trimitere email

### Frontend
- [ ] Secțiune documente în pagina vehiculului și șoferului
- [ ] Upload drag-and-drop
- [ ] Listă notificări în header (clopoțel) cu badge număr necitite
- [ ] Pagină `/dashboard/notifications`
- [ ] Badge "Expirat" / "Expiră în X zile" pe documente

**Criteriu de done:** un document ITP expirat generează automat email de alertă, vizibil și în interfață.

---

## Etapa 5 — Alimentări & Consum Combustibil (Săptămâna 9)

**Obiectiv:** înregistrare alimentări, calcul consum automat, grafice.

### Backend
- [ ] Model `FuelEntry`: vehicul FK, dată, litri, cost, km la momentul alimentării, tip combustibil
- [ ] `GET/POST/PUT/DELETE /vehicles/{id}/fuel`
- [ ] Calcul automat consum (l/100km) între alimentări consecutive
- [ ] Endpoint `GET /vehicles/{id}/fuel/stats` — consum mediu, total cost, evoluție lunară
- [ ] Validare: km nu pot fi mai mici decât ultima înregistrare
- [ ] Teste

### Frontend
- [ ] Secțiune "Alimentări" în pagina vehiculului
- [ ] Formular adăugare alimentare
- [ ] Grafic consum lunar (recharts sau chart.js)
- [ ] Card statistici: consum mediu, cost total luna curentă

**Criteriu de done:** se pot înregistra alimentări și se vede evoluția consumului pe grafic.

---

## Etapa 6 — Revizii & Mentenanță (Săptămâna 10)

**Obiectiv:** programare și urmărire revizii, alerte la depășire interval.

### Backend
- [ ] Model `Maintenance`: vehicul FK, tip revizie, dată efectuată, km la revizie, dată/km viitoare, cost, service
- [ ] CRUD `/vehicles/{id}/maintenance`
- [ ] Worker Celery: alertă dacă km actuali depășesc km planificați pentru revizie
- [ ] Endpoint `GET /vehicles/{id}/maintenance/next` — următoarea revizie planificată
- [ ] Teste

### Frontend
- [ ] Secțiune "Revizii" în pagina vehiculului
- [ ] Timeline revizii efectuate
- [ ] Card "Următoarea revizie" cu progress bar (km parcurși / km la revizie)
- [ ] Alertă vizuală dacă revizia e depășită

**Criteriu de done:** sistemul avertizează automat când un vehicul trebuie dus la revizie.

---

## Etapa 7 — Incidente (Săptămâna 11)

**Obiectiv:** înregistrare și urmărire incidente/accidente.

### Backend
- [ ] Model `Incident`: vehicul FK, șofer FK, dată, tip, descriere, cost estimat, status, documente atașate
- [ ] CRUD `/incidents`
- [ ] Filtrare per vehicul, șofer, status, perioadă
- [ ] Teste

### Frontend
- [ ] Pagină `/dashboard/incidents`
- [ ] Formular incident nou cu upload foto/document
- [ ] Status badge (deschis / în investigație / rezolvat)
- [ ] Filtre și căutare

**Criteriu de done:** un incident poate fi înregistrat, urmărit și marcat ca rezolvat.

---

## Etapa 8 — Dashboard & Rapoarte PDF (Săptămâna 12)

**Obiectiv:** vizualizare centralizată a flotei, exporturi PDF.

### Backend
- [ ] Endpoint `GET /dashboard/stats` — KPI-uri: vehicule active, documente expirate, costuri luna curentă, incidente deschise
- [ ] Endpoint `GET /reports/vehicles/{id}` — raport complet vehicul
- [ ] Serviciu PDF (WeasyPrint sau ReportLab) — generare ca fișier descărcabil
- [ ] Endpoint `GET /reports/fleet` — raport flotă companie, perioadă selectabilă
- [ ] Export CSV pentru alimentări și costuri

### Frontend
- [ ] Dashboard `/dashboard` cu carduri KPI
- [ ] Grafice: costuri per lună, distribuție pe vehicule
- [ ] Buton "Descarcă raport PDF" în pagina vehiculului
- [ ] Pagină `/dashboard/reports` cu filtre perioadă

**Criteriu de done:** un manager poate genera și descărca un raport PDF complet pentru orice vehicul.

---

## Etapa 9 — Securitate & Calitate (Săptămâna 13)

**Obiectiv:** aplicația e sigură și testată înainte de lansare.

### Securitate
- [ ] Rate limiting global (slowapi + Redis) pe toate endpoint-urile
- [ ] CORS configurat strict (doar domeniul frontend-ului)
- [ ] Security headers în FastAPI (X-Content-Type-Options, X-Frame-Options, etc.)
- [ ] Model `AuditLog` — înregistrează cine a modificat ce și când
- [ ] Teste penetrare basic: SQLi, XSS reflected, IDOR între companii
- [ ] Rotire automată refresh tokens la fiecare folosire
- [ ] Backup automat PostgreSQL (script cron în Docker)

### Calitate
- [ ] Acoperire teste backend ≥ 70% (pytest + coverage)
- [ ] Linting: ruff + mypy pentru backend, eslint + prettier pentru frontend
- [ ] Teste E2E cu Playwright: login, adăugare vehicul, descărcare PDF
- [ ] Documentație API validată (FastAPI `/docs`)

**Criteriu de done:** 0 vulnerabilități IDOR, acoperire teste ≥ 70%, CI trece fără erori.

---

## Etapa 10 — Deployment & CI/CD (Săptămâna 14)

**Obiectiv:** aplicația rulează în producție, deploymentul e automatizat.

### Infrastructură
- [ ] `Dockerfile` multi-stage pentru backend
- [ ] `Dockerfile` pentru frontend
- [ ] `docker-compose.prod.yml`
- [ ] GitHub Actions:
  - [ ] La PR: rulează teste + lint
  - [ ] La merge în `main`: build Docker image + deploy
- [ ] Variabile de mediu gestionate prin GitHub Secrets

### Monitorizare & Domeniu
- [ ] Health check monitorizat (UptimeRobot sau similar)
- [ ] Logging centralizat + Sentry pentru erori
- [ ] DNS configurat + SSL automat (Let's Encrypt / Caddy)
- [ ] Redirect HTTP → HTTPS

**Criteriu de done:** un push pe `main` deployează automat, aplicația e accesibilă pe domeniu cu HTTPS.

---

## Etapa 11 — SaaS & Abonamente (Săptămânile 15–16)

**Obiectiv:** monetizare — companii plătesc un abonament lunar.

- [ ] Integrare Stripe — checkout, webhook plată confirmată
- [ ] Model `Subscription`: plan (Free/Pro/Enterprise), dată expirare, status
- [ ] Limite per plan: număr vehicule, număr șoferi, export PDF da/nu
- [ ] Middleware care verifică limitele la fiecare request relevant
- [ ] Pagină `/dashboard/billing` — plan curent, upgrade, factură
- [ ] Email automat la expirare abonament (3 zile înainte)
- [ ] Plan Free: 3 vehicule, fără PDF, fără AI
- [ ] Plan Pro: nelimitat, toate funcțiile

**Criteriu de done:** o companie se poate abona, plăti și accesa funcțiile corespunzătoare planului.

---

## Etapa 12 — AI Predictions (Săptămânile 17–18)

**Obiectiv:** predicții utile bazate pe datele existente (disponibil pe plan Pro).

- [ ] Predicție consum viitor (regresie liniară pe istoricul alimentărilor)
- [ ] Predicție dată optimă pentru revizie (bazată pe km medii parcurși/zi)
- [ ] Detectare anomalii consum (consum brusc mai mare → posibilă problemă)
- [ ] Estimare cost total flotă pentru luna viitoare
- [ ] Endpoint `GET /vehicles/{id}/ai/predictions`
- [ ] Card "AI Insights" în pagina vehiculului (doar Pro)

**Criteriu de done:** predicțiile apar în interfață și sunt bazate pe date reale, nu hardcodate.

---

## Sumar etape

| Etapă | Descriere | Durată | Status |
|-------|-----------|--------|--------|
| 0 | Fundație & Setup | 1 săpt. | `[~]` |
| 1 | Autentificare & Multi-tenant | 2 săpt. | `[ ]` |
| 2 | Vehicule | 2 săpt. | `[ ]` |
| 3 | Șoferi | 1 săpt. | `[ ]` |
| 4 | Documente & Notificări | 2 săpt. | `[ ]` |
| 5 | Alimentări & Consum | 1 săpt. | `[ ]` |
| 6 | Revizii & Mentenanță | 1 săpt. | `[ ]` |
| 7 | Incidente | 1 săpt. | `[ ]` |
| 8 | Dashboard & Rapoarte PDF | 1 săpt. | `[ ]` |
| 9 | Securitate & Calitate | 1 săpt. | `[ ]` |
| 10 | Deployment & CI/CD | 1 săpt. | `[ ]` |
| 11 | SaaS & Abonamente | 2 săpt. | `[ ]` |
| 12 | AI Predictions | 2 săpt. | `[ ]` |

**MVP (Etapele 0–10):** ~14 săptămâni  
**Produs complet cu SaaS + AI (Etapele 0–12):** ~18 săptămâni

---

## Ordine de lucru

```
0 → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 → 9 → 10
                          ↑
                 (5, 6, 7 pot merge în paralel după Etapa 2)

MVP lansat → 11 → 12
```


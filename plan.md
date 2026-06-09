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
- [x] Creare repo Git cu structura monorepo (`/backend`, `/frontend`, `/infra`)
- [x] `docker-compose.yml` cu: PostgreSQL, Redis, RabbitMQ
- [x] Variabile de mediu `.env` cu template `.env.example`
- [x] Makefile cu comenzi: `make dev`, `make test`, `make migrate`

### Backend — schelet
- [x] Proiect FastAPI inițial cu `pyproject.toml` (poetry sau uv)
- [x] Structura de foldere:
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
- [x] Configurare Alembic + migrație inițială
- [x] Health check endpoint `GET /api/v1/health`
- [x] Logging structurat (structlog sau standard logging cu JSON formatter)

### Frontend — schelet
- [x] Proiect Next.js 15 cu App Router, Tailwind CSS, TypeScript
- [x] Structura de foldere:
  ```
  frontend/
  ├── app/
  ├── components/ui/
  ├── lib/              # api client, utils
  └── hooks/
  ```
- [x] Pagină placeholder `/dashboard`

**Criteriu de done:** `make dev` pornește toate serviciile, `/health` returnează 200, frontend-ul se încarcă pe `localhost:3000`. ✅

---

## Etapa 1 — Autentificare & Multi-tenant (Săptămânile 2–3)

**Obiectiv:** utilizatorii se pot înregistra, autentifica, aparțin unei companii izolate.

### Backend
- [x] Model `Company` (tenant) + model `User` cu `company_id`
- [x] Migrație baze de date pentru `companies` și `users`
- [x] `POST /auth/register` — înregistrare companie + admin
- [x] `POST /auth/login` — returnează JWT access token (15 min) + refresh token (7 zile)
- [x] `POST /auth/refresh` — reînnoire token
- [x] `POST /auth/logout` — invalidare refresh token (Redis blacklist)
- [x] Middleware de autentificare — injectează `current_user` și `current_company`
- [x] Role-based access: `admin`, `manager`, `driver` (decorator `require_role`)
- [x] Rate limiting pe `/auth/*` (Redis + slowapi): max 5 req/min per IP
- [x] Row-level isolation: toate query-urile filtrează automat după `company_id`
- [x] Teste: register, login, token refresh, acces cross-tenant blocat

### Frontend
- [x] Pagini `/login` și `/register` (form cu validare client-side)
- [x] Integrare API auth cu cookie httpOnly pentru refresh token
- [x] Middleware Next.js pentru rute protejate → redirect la `/login`
- [x] Context `useAuth()` cu user + company curent
- [x] Layout autentificat cu sidebar

**Criteriu de done:** un utilizator se poate înregistra, loga, iar datele sale sunt complet izolate de altă companie. ✅

---

## Etapa 2 — Modulul Vehicule (Săptămânile 4–5)

**Obiectiv:** CRUD complet pentru vehicule, vizibil în UI.

### Backend
- [x] Model `Vehicle`: număr înmatriculare, marcă, model, an, km actuali, status, `company_id`
- [x] Migrație
- [x] `GET /vehicles` — listă paginată + filtrare (status, marcă)
- [x] `GET /vehicles/{id}` — detalii vehicul
- [x] `POST /vehicles` — creare (admin/manager)
- [x] `PUT /vehicles/{id}` — editare
- [x] `DELETE /vehicles/{id}` — soft delete (câmp `deleted_at`)
- [x] Validări Pydantic: număr înmatriculare unic per companie, an valid
- [x] Teste CRUD + permisiuni

### Frontend
- [x] Pagină `/dashboard/vehicles` — tabel cu vehicule, filtre, paginare
- [x] Modal/pagină `Vehicul nou`
- [x] Pagină `/dashboard/vehicles/[id]` — detalii vehicul
- [x] Status badge colorat (activ, în reparație, retras)
- [x] Căutare după număr sau marcă

**Criteriu de done:** un manager poate adăuga, edita și vedea vehiculele companiei sale. ✅

---

## Etapa 3 — Modulul Șoferi (Săptămâna 6)

**Obiectiv:** gestionare șoferi, asociere la vehicule.

### Backend
- [x] Model `Driver`: nume, CNP (criptat), telefon, email, permis categorie + expirare, `company_id`
- [x] `GET/POST/PUT/DELETE /drivers` — CRUD complet
- [x] Asociere șofer–vehicul (câmp `assigned_vehicle_id` sau tabel pivot)
- [x] Alertă dacă permisul expiră în < 30 zile (query la list)
- [x] Criptare câmp CNP (Fernet sau AES-256)
- [x] Teste + validare expirare permis

### Frontend
- [x] Pagină `/dashboard/drivers` — tabel șoferi
- [x] Modal adăugare/editare șofer
- [x] Badge "Permis expirat" / "Expiră curând"
- [x] Asociere vehicul din interfață

**Criteriu de done:** șoferii pot fi adăugați și asociați la vehicule, permisele expirate sunt vizibile. ✅

---

## Etapa 4 — Documente & Notificări de Expirare (Săptămânile 7–8)

**Obiectiv:** upload documente, notificări automate la expirare (ITP, RCA, CASCO, permise).

### Backend
- [x] Model `Document`: tip, vehicul/șofer FK, dată expirare, fișier path, `company_id`
- [x] Upload fișiere (S3 sau MinIO local) — endpoint `POST /documents/upload`
- [x] `GET /documents` filtrat după entitate (vehicul sau șofer)
- [x] Worker Celery: job zilnic care verifică expirările (30, 14, 7, 1 zile înainte)
- [x] Serviciu email (SendGrid sau SMTP): template HTML pentru notificări
- [x] Stocare notificări în DB + marcare "citit"
- [x] Teste: upload, job expirare, trimitere email

### Frontend
- [x] Secțiune documente în pagina vehiculului și șoferului
- [x] Upload drag-and-drop
- [x] Listă notificări în header (clopot) cu badge număr necitite
- [x] Pagină `/dashboard/notifications`
- [x] Badge "Expirat" / "Expiră în X zile" pe documente

**Criteriu de done:** un document ITP expirat generează automat email de alertă, vizibil și în interfață. ✅

---

## Etapa 5 — Alimentări & Consum Combustibil (Săptămâna 9)

**Obiectiv:** înregistrare alimentări, calcul consum automat, grafice.

### Backend
- [x] Model `FuelEntry`: vehicul FK, dată, litri, cost, km la momentul alimentării, tip combustibil
- [x] `GET/POST/PUT/DELETE /vehicles/{id}/fuel`
- [x] Calcul automat consum (l/100km) între alimentări consecutive
- [x] Endpoint `GET /vehicles/{id}/fuel/stats` — consum mediu, total cost, evoluție lunară
- [x] Validare: km nu pot fi mai mici decât ultima înregistrare
- [x] Teste

### Frontend
- [x] Secțiune "Alimentări" în pagina vehiculului
- [x] Formular adăugare alimentare
- [x] Grafic consum lunar (recharts)
- [x] Card statistici: consum mediu, cost total luna curentă

**Criteriu de done:** se pot înregistra alimentări și se vede evoluția consumului pe grafic. ✅

---

## Etapa 6 — Revizii & Mentenanță (Săptămâna 10)

**Obiectiv:** programare și urmărire revizii, alerte la depășire interval.

### Backend
- [x] Model `Maintenance`: vehicul FK, tip revizie, dată efectuată, km la revizie, dată/km viitoare, cost, service
- [x] CRUD `/vehicles/{id}/maintenance`
- [x] Worker Celery: alertă dacă km actuali depășesc km planificați pentru revizie
- [x] Endpoint `GET /vehicles/{id}/maintenance/next` — următoarea revizie planificată
- [x] Teste

### Frontend
- [x] Secțiune "Revizii" în pagina vehiculului
- [x] Timeline revizii efectuate
- [x] Card "Următoarea revizie" cu progress bar (km parcurși / km la revizie)
- [x] Alertă vizuală dacă revizia e depășită

**Criteriu de done:** sistemul avertizează automat când un vehicul trebuie dus la revizie. ✅

---

## Etapa 7 — Incidente (Săptămâna 11)

**Obiectiv:** înregistrare și urmărire incidente/accidente.

### Backend
- [x] Model `Incident`: vehicul FK, șofer FK, dată, tip, descriere, cost estimat, status, documente atașate
- [x] CRUD `/incidents`
- [x] Filtrare per vehicul, șofer, status, perioadă
- [x] Teste

### Frontend
- [x] Pagină `/dashboard/incidents`
- [x] Formular incident nou cu upload foto/document
- [x] Status badge (deschis / în investigație / rezolvat)
- [x] Filtre și căutare

**Criteriu de done:** un incident poate fi înregistrat, urmărit și marcat ca rezolvat. ✅

---

## Etapa 8 — Dashboard & Rapoarte PDF (Săptămâna 12)

**Obiectiv:** vizualizare centralizată a flotei, exporturi PDF.

### Backend
- [x] Endpoint `GET /dashboard/stats` — KPI-uri: vehicule active, documente expirate, costuri luna curentă, incidente deschise
- [x] Endpoint `GET /reports/vehicles/{id}` — raport complet vehicul
- [x] Serviciu PDF (WeasyPrint sau ReportLab) — generare ca fișier descărcabil
- [x] Endpoint `GET /reports/fleet` — raport flotă companie, perioadă selectabilă
- [x] Export CSV pentru alimentări și costuri

### Frontend
- [x] Dashboard `/dashboard` cu carduri KPI
- [x] Grafice: costuri per lună, distribuție pe vehicule
- [x] Buton "Descarcă raport PDF" în pagina vehiculului
- [x] Pagină `/dashboard/reports` cu filtre perioadă

**Criteriu de done:** un manager poate genera și descărca un raport PDF complet pentru orice vehicul. ✅

---

## Etapa 9 — Securitate & Calitate (Săptămâna 13)

**Obiectiv:** aplicația e sigură și testată înainte de lansare.

### Securitate
- [x] Rate limiting global (slowapi + Redis) pe toate endpoint-urile
- [x] CORS configurat strict (doar domeniul frontend-ului)
- [x] Security headers în FastAPI (X-Content-Type-Options, X-Frame-Options, etc.)
- [x] Model `AuditLog` — înregistrează cine a modificat ce și când
- [x] Teste penetrare basic: SQLi, XSS reflected, IDOR între companii
- [x] Rotire automată refresh tokens la fiecare folosire
- [x] Backup automat PostgreSQL (script cron în Docker)

### Calitate
- [x] Acoperire teste backend ≥ 70% (pytest + coverage)
- [x] Linting: ruff + mypy pentru backend, eslint + prettier pentru frontend
- [x] Teste E2E cu Playwright: login, adăugare vehicul, descărcare PDF
- [x] Documentație API validată (FastAPI `/docs`)

**Criteriu de done:** 0 vulnerabilități IDOR, acoperire teste ≥ 70%, CI trece fără erori. ✅

---

## Etapa 10 — Deployment & CI/CD (Săptămâna 14)

**Obiectiv:** aplicația rulează în producție, deploymentul e automatizat.

### Infrastructură
- [x] `Dockerfile` multi-stage pentru backend (builder + runtime non-root)
- [x] `Dockerfile` pentru frontend (standalone Next.js)
- [x] `docker-compose.prod.yml`
- [x] GitHub Actions:
  - [x] La PR: rulează teste + lint
  - [x] La merge în `main`: build Docker image + deploy
- [x] Variabile de mediu gestionate prin GitHub Secrets

### Monitorizare & Domeniu
- [x] Health check monitorizat (HEALTHCHECK în Dockerfile + endpoint `/health`)
- [x] Logging centralizat + Sentry pentru erori
- [x] Caddy cu SSL automat (Let's Encrypt)
- [x] Redirect HTTP → HTTPS

**Criteriu de done:** un push pe `main` deployează automat, aplicația e accesibilă pe domeniu cu HTTPS. ✅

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
| 0 | Fundație & Setup | 1 săpt. | `[x]` |
| 1 | Autentificare & Multi-tenant | 2 săpt. | `[x]` |
| 2 | Vehicule | 2 săpt. | `[x]` |
| 3 | Șoferi | 1 săpt. | `[x]` |
| 4 | Documente & Notificări | 2 săpt. | `[x]` |
| 5 | Alimentări & Consum | 1 săpt. | `[x]` |
| 6 | Revizii & Mentenanță | 1 săpt. | `[x]` |
| 7 | Incidente | 1 săpt. | `[x]` |
| 8 | Dashboard & Rapoarte PDF | 1 săpt. | `[x]` |
| 9 | Securitate & Calitate | 1 săpt. | `[x]` |
| 10 | Deployment & CI/CD | 1 săpt. | `[x]` |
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



1. Adaugă un modul de “Activity Log” global
Ai audit log, dar un activity log vizibil în UI ajută enorm:

cine a adăugat un vehicul

cine a șters un document

cine a modificat km

Este util pentru companii și crește încrederea.

2. Adaugă un modul de “Tasks / Reminders”
Fleetly poate deveni și mai util dacă permite:

sarcini pentru șoferi

sarcini pentru manageri

checklist-uri pentru revizii

Nu e obligatoriu, dar e un diferențiator.

3. Adaugă Webhooks pentru integrări viitoare
Chiar dacă nu le implementezi acum:

webhook “document expirat”

webhook “incident nou”

webhook “alimentare nouă”

Asta permite integrarea cu ERP, CRM, contabilitate.

4. Adaugă un modul de “Import CSV”
Companiile au deja date.
Un import simplu:

vehicule

șoferi

alimentări

Crește adoptarea.

5. Adaugă un modul de “Mobile App Ready API”
Nu trebuie să faci aplicația acum, dar:

endpoint-uri optimizate pentru mobil

token device

push notifications

Te pregătește pentru aplicația mobilă.
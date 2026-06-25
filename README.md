# IoT Monitoring Platform

Application **cloud-native** de monitoring IoT : 3 microservices FastAPI, frontend React, infrastructure conteneurisée (Docker + Kubernetes).

## Architecture

```
React Frontend (Vite + TypeScript + Tailwind)
        │
        │  REST + Socket.IO
        ▼
    [Nginx Gateway :8080]
     /        |         \
Signing  Device Mgmt  Monitoring
 :8000      :8001       :8002
PostgreSQL PostgreSQL  MongoDB
Redis      Redis       Socket.IO
              │              ▲
              └── RabbitMQ ──┘
```

Documentation détaillée : [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## Démarrage rapide

```bash
cp .env.example .env
docker compose up --build -d
# → http://localhost:8080
```

| URL | Description |
|-----|-------------|
| http://localhost:8080 | Gateway — UI + API + WebSocket |
| http://localhost:3000 | Frontend seul |
| http://localhost:15672 | RabbitMQ Management (guest/guest) |

## Structure du projet

| Dossier | Rôle |
|---------|------|
| `signing/` | Authentification JWT |
| `device-management/` | CRUD devices & capteurs, Redis, RabbitMQ |
| `monitoring/` | Consumer RabbitMQ, MongoDB, Socket.IO |
| `frontend/` | Dashboard React |
| `iot-devices/` | Simulateur capteurs IoT |
| `nginx/` | API Gateway |
| `k8s/` | Manifests Kubernetes |

## Tests

```bash
pip install -r tests/requirements.txt
python tests/smoke_test.py
```

## Licence

© M.lahmer 2025 — Cloud-native Monitoring App v2

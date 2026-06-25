# Architecture — IoT Monitoring Platform

## Vue globale

```mermaid
flowchart TB
    subgraph client [Client]
        Browser[React Frontend]
    end

    subgraph gateway [API Gateway]
        Nginx[Nginx :8080]
    end

    subgraph backend [Microservices FastAPI]
        Signing[signing :8000]
        Devices[device-management :8001]
        Mon[monitoring :8002]
    end

    subgraph data [Données]
        PG_A[(PostgreSQL db_auth)]
        PG_D[(PostgreSQL db_devices)]
        Mongo[(MongoDB)]
        Redis[(Redis)]
    end

    subgraph messaging [Messaging]
        RMQ[RabbitMQ iot_events]
    end

    Browser -->|HTTP REST| Nginx
    Browser -->|Socket.IO| Nginx
    Nginx --> Signing
    Nginx --> Devices
    Nginx --> Mon
  Nginx --> Browser

    Signing --> PG_A
    Devices --> PG_D
    Devices --> Redis
    Devices -->|publish device.*| RMQ
    Mon --> Mongo
    RMQ -->|consume| Mon
    Mon -->|emit realtime| Browser

    Devices -.->|JWT HS256| Signing
    Mon -.->|JWT HS256| Signing
```

## Structure du monorepo

```
iot-monitoring-app/
├── signing/                 # Auth JWT (port 8000)
├── device-management/       # CRUD devices + capteurs (8001)
├── monitoring/              # Télémétrie + Socket.IO (8002)
├── frontend/                # Dashboard React (Vite)
├── iot-devices/             # Simulateur IoT
├── nginx/                   # Config gateway
├── k8s/                     # Manifests Kubernetes
├── tests/                   # Smoke tests
├── docs/                    # Documentation
├── docker-compose.yml
├── .env.example
└── README.md
```

## Couches par microservice (pattern commun)

Chaque service Python suit la même organisation :

```
service/
├── main.py              # Bootstrap FastAPI, CORS, /health
├── controllers/         # Routes HTTP (couche API)
├── services/            # Logique métier (ou dal/ pour signing)
├── models/              # SQLAlchemy ORM (ou entities/ signing)
├── schemas/             # Pydantic request/response (ou dto/)
├── helpers/             # Config, JWT, RabbitMQ, logs
├── logs/                # Fichiers log runtime (.gitkeep)
├── Dockerfile
├── requirements.txt
└── k8s/                 # Deployment local au service
```

| Couche | Responsabilité |
|--------|----------------|
| **controllers** | Endpoints REST, validation entrée, auth dependency |
| **services** | Règles métier, cache, publication events |
| **models / entities** | Persistance (SQLAlchemy ou documents Mongo) |
| **schemas / dto** | Contrats API (`ApiResponse` wrapper) |
| **helpers** | DB engine, Redis, RabbitMQ, JWT, logging |

## Flux de données télémétrie

```
IoT Device / Simulator
        │ POST /devices/{id}/telemetry
        ▼
 device-management
        │ publish → exchange iot_events / routing device.telemetry
        ▼
    RabbitMQ
        │ consume (background thread)
        ▼
   monitoring
        ├── insert MongoDB (collection telemetry)
        └── Socket.IO emit → telemetry_update
                ▼
           React Dashboard (live charts)
```

## Flux authentification

1. `POST /auth/register` ou `/auth/login` → **signing**
2. JWT HS256 (`sub`, `exp`) retourné au client
3. Client stocke token → header `Authorization: Bearer`
4. **device-management** et **monitoring** valident le JWT localement (`JWT_SECRET` partagé)

## Stack technique

| Composant | Technologie |
|-----------|-------------|
| signing | FastAPI, SQLAlchemy, PostgreSQL, python-jose |
| device-management | FastAPI, SQLAlchemy, PostgreSQL, Redis, pika |
| monitoring | FastAPI, Motor (MongoDB), python-socketio, pika |
| frontend | React 18, Vite, TypeScript, Tailwind, Recharts, Leaflet |
| infra | Docker Compose, Nginx, RabbitMQ, Redis |

## Ports (développement local)

| Service | Port hôte | Description |
|---------|-----------|-------------|
| nginx-gateway | **8080** | Point d'entrée unique (UI + API + WebSocket) |
| frontend (direct) | 3000 | UI seule, sans proxy API |
| signing | 8000 | Auth direct |
| device-management | 8001 | Devices direct |
| monitoring | 8003 | API + Socket.IO direct |
| RabbitMQ UI | 15672 | guest/guest |

## Kubernetes

Namespace : `monitoring-app`

```
k8s/
├── namespace.yaml
├── secrets/app-secrets.yaml      # JWT + mots de passe (démo)
├── databases/                    # PostgreSQL x2, MongoDB
├── infra/                        # Redis, RabbitMQ, Nginx gateway
├── signing/deployment.yaml
├── device-management/deployment.yaml
├── monitoring/deployment.yaml
└── frontend/deployment.yaml
```

## Sécurité (production)

- Remplacer `JWT_SECRET` et mots de passe DB dans `.env` / Kubernetes Secrets
- Ne jamais committer `.env` réel
- `k8s/secrets/app-secrets.yaml` contient des valeurs **démo** uniquement

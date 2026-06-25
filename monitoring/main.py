from contextlib import asynccontextmanager

import socketio
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from controllers.monitoring_controller import router
from helpers.rabbitmq_consumer import start_consumer
from helpers.socketio_manager import sio


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_consumer()
    yield


monitoring_api = FastAPI(
    title="Monitoring",
    description="IoT Monitoring microservice",
    lifespan=lifespan,
)

monitoring_api.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:80"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

monitoring_api.include_router(router)


@monitoring_api.get("/health")
def health():
    return {"status": "ok", "service": "monitoring", "version": "1.0.0"}


app = socketio.ASGIApp(sio, other_asgi_app=monitoring_api)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8002, reload=True)

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from controllers.auth_controller import router as users_router, auth_router
from helpers.config import Base, engine

app = FastAPI(
    title="Authentication app",
    description="Micro service signing app",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:80"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)
app.include_router(users_router)
app.include_router(auth_router)


@app.get("/health")
def health():
    return {"status": "ok", "service": "signing", "version": "1.0.0"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", reload=True)

import socketio

from helpers.config import SOCKETIO_CORS_ORIGIN

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=[SOCKETIO_CORS_ORIGIN, "http://localhost:80", "http://localhost:3000"],
    logger=False,
    engineio_logger=False,
)


async def emit_telemetry(data: dict) -> None:
    await sio.emit("telemetry_update", data)
    device_id = data.get("device_id")
    if device_id:
        await sio.emit("telemetry_update", data, room=f"device:{device_id}")


async def emit_device_status(data: dict) -> None:
    await sio.emit("device_status", data)
    device_id = data.get("device_id")
    if device_id:
        await sio.emit("device_status", data, room=f"device:{device_id}")


async def emit_new_device(data: dict) -> None:
    await sio.emit("new_device", data)


@sio.event
async def connect(sid, environ, auth):
    token = None
    if auth and isinstance(auth, dict):
        token = auth.get("token")
    if not token:
        query = environ.get("QUERY_STRING", "")
        for part in query.split("&"):
            if part.startswith("token="):
                token = part.split("=", 1)[1]
    from helpers.jwt_helper import decode_token

    if not token or not decode_token(token):
        return False
    return True


@sio.event
async def join_device(sid, data):
    device_id = data.get("device_id")
    if device_id:
        await sio.enter_room(sid, f"device:{device_id}")


@sio.event
async def leave_device(sid, data):
    device_id = data.get("device_id")
    if device_id:
        await sio.leave_room(sid, f"device:{device_id}")

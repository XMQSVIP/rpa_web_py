import asyncio
import base64
import json
import uuid as _uuid
from typing import Any, Dict

from fastapi import FastAPI, Request
from fastapi import WebSocket
from fastapi import Query
import uvicorn


def _gen_event_id() -> str:
    return str(_uuid.uuid4())


def _gen_time() -> int:
    return int(asyncio.get_event_loop().time())


def _tojson(msg: Dict[str, Any]) -> str:
    return json.dumps(msg, ensure_ascii=False)


class BridgeState:
    def __init__(self):
        self.connections: Dict[str, WebSocket] = {}
        self.awaiters: Dict[str, asyncio.Future] = {}


state = BridgeState()
app = FastAPI()


async def _send(ws: WebSocket, payload: Dict[str, Any]):
    await ws.send_text(_tojson(payload))


def _base_msg(channel: str, key: str, uuid: str, send_uuid: str, data: Any) -> Dict[str, Any]:
    return {
        "reply_event_id": None,
        "event_id": _gen_event_id(),
        "event_time": _gen_time(),
        "channel": channel,
        "key": key,
        "uuid": uuid,
        "send_uuid": send_uuid,
        "need_ack": False,
        "data": data,
    }


def _pong_msg() -> Dict[str, Any]:
    return {
        "reply_event_id": None,
        "event_id": _gen_event_id(),
        "event_time": _gen_time(),
        "channel": "pong",
        "key": "",
        "uuid": "",
        "send_uuid": "",
        "need_ack": False,
        "data": None,
    }


@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket, token: str = Query(default=None)):
    await ws.accept()
    try:
        raw = token or ""
        uuid = base64.b64decode(raw).decode("utf-8") if raw else ""
    except Exception:
        uuid = ""
    if not uuid:
        await ws.close()
        return
    state.connections[uuid] = ws

    for k in ("backgroundInject", "contentInject"):
        msg = _base_msg("browser", k, "$root$", uuid, "standalone")
        await _send(ws, msg)

    try:
        while True:
            text = await ws.receive_text()
            data = json.loads(text)
            ch = data.get("channel")
            if ch == "ping":
                await _send(ws, _pong_msg())
                continue
            rep_id = data.get("reply_event_id")
            if rep_id and rep_id in state.awaiters:
                fut = state.awaiters.pop(rep_id)
                if not fut.done():
                    fut.set_result(data.get("data"))
    except Exception:
        pass
    finally:
        if uuid in state.connections and state.connections[uuid] is ws:
            del state.connections[uuid]


@app.post("/browser/transition")
async def transition(request: Request):
    body = await request.json()
    key = body.get("key")
    data = body.get("data")
    browser_type = body.get("browser_type")
    timeout = float(body.get("time_out", 10))
    if not key or data is None or not browser_type:
        return {"data": {"code": "5001", "msg": "PARAMETER ERROR"}}

    target = f"${browser_type}$"
    ws = state.connections.get(target)
    if not ws:
        return {"data": {"code": "5001", "msg": "browser not connected"}}

    msg = _base_msg("browser", key, "$root$", target, data)
    fut = asyncio.get_event_loop().create_future()
    state.awaiters[msg["event_id"]] = fut
    await _send(ws, msg)
    try:
        res = await asyncio.wait_for(fut, timeout=timeout)
        return {"data": res}
    except asyncio.TimeoutError:
        return {"data": {"code": "5001", "msg": "timeout"}}


@app.get("/debug/connections")
async def debug_connections():
    return {"connections": list(state.connections.keys())}


def start(host: str = "0.0.0.0", port: int = 9082):
    uvicorn.run(app, host=host, port=port)

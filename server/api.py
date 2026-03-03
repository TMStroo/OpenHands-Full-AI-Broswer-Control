import asyncio
import json
from fastapi import FastAPI, HTTPException, Header, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
import os

import config
from agent.core import Agent

app = FastAPI(title="OpenHands Agent", version="1.0")

agent = Agent()

ws_connections: list[WebSocket] = []


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    status: str


def verify_token(authorization: str = Header(default="")):
    token = authorization.replace("Bearer ", "")
    if token != config.AUTH_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid token")


@app.get("/health")
async def health():
    return {"status": "ok", "agent": agent.check_status()}


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, authorization: str = Header(default="")):
    verify_token(authorization)

    if agent.is_running:
        raise HTTPException(status_code=429, detail="Agent is busy with another task")

    async def ws_broadcast(event_type: str, data: dict):
        message = json.dumps({"event": event_type, **data})
        dead = []
        for ws in ws_connections:
            try:
                await ws.send_text(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            ws_connections.remove(ws)

    agent.add_callback(ws_broadcast)

    response = await agent.run(req.message)

    if ws_broadcast in agent._callbacks:
        agent._callbacks.remove(ws_broadcast)

    return ChatResponse(response=response, status="ok")


@app.post("/reset")
async def reset(authorization: str = Header(default="")):
    verify_token(authorization)
    agent.reset()
    return {"status": "ok", "message": "Memory cleared"}


@app.get("/history")
async def history(authorization: str = Header(default="")):
    verify_token(authorization)
    msgs = [
        m for m in agent.memory.get_messages()
        if m["role"] != "system"
    ]
    return {"messages": msgs}


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()

    try:
        data = await asyncio.wait_for(ws.receive_text(), timeout=10)
        auth = json.loads(data)
        if auth.get("token") != config.AUTH_TOKEN:
            await ws.send_text(json.dumps({"event": "error", "content": "Invalid token"}))
            await ws.close()
            return
        await ws.send_text(json.dumps({"event": "connected", "content": "✅ Authenticated"}))
    except Exception:
        await ws.close()
        return

    ws_connections.append(ws)

    try:
        while True:
            data = await ws.receive_text()
            msg = json.loads(data)

            if msg.get("type") == "chat":
                if agent.is_running:
                    await ws.send_text(json.dumps({
                        "event": "error",
                        "content": "Agent is busy"
                    }))
                    continue

                async def run_agent():
                    async def ws_notify(event_type, event_data):
                        try:
                            await ws.send_text(json.dumps({"event": event_type, **event_data}))
                        except Exception:
                            pass

                    agent.add_callback(ws_notify)
                    await agent.run(msg["message"])
                    if ws_notify in agent._callbacks:
                        agent._callbacks.remove(ws_notify)

                asyncio.create_task(run_agent())

            elif msg.get("type") == "reset":
                agent.reset()
                await ws.send_text(json.dumps({"event": "reset", "content": "Memory cleared"}))

    except WebSocketDisconnect:
        if ws in ws_connections:
            ws_connections.remove(ws)


@app.get("/")
async def serve_ui():
    ui_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    return FileResponse(ui_path)


def start_server():
    import uvicorn
    print(f"\n🌐 OpenHands Server starting at http://0.0.0.0:{config.SERVER_PORT}")
    print(f"📱 Connect from phone: http://<YOUR-PC-IP>:{config.SERVER_PORT}")
    print(f"🔑 Auth token: {config.AUTH_TOKEN}\n")
    uvicorn.run(app, host=config.SERVER_HOST, port=config.SERVER_PORT)

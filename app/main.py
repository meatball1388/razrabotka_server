import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Query, Depends
from typing import List, Dict, Set
from .routers import tasks, users, admin
from .schemas import RoomInfo

app = FastAPI(title="Task Management API")

# Healthcheck
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "env": os.getenv("APP_ENV", "local")
    }

# WebSocket Logic
class RoomManager:
    def __init__(self):
        # room_id -> {username -> websocket}
        self.rooms: Dict[str, Dict[str, WebSocket]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        if room_id not in self.rooms:
            self.rooms[room_id] = {}
        self.rooms[room_id][username] = websocket
        
        # Notify others
        await self.broadcast(room_id, {
            "type": "message",
            "room_id": room_id,
            "username": "system",
            "text": f"{username} joined the room"
        })

    def disconnect(self, room_id: str, username: str):
        if room_id in self.rooms and username in self.rooms[room_id]:
            del self.rooms[room_id][username]
            if not self.rooms[room_id]:
                del self.rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict):
        if room_id in self.rooms:
            for username, websocket in self.rooms[room_id].items():
                await websocket.send_json(payload)

    def get_users(self, room_id: str) -> List[str]:
        if room_id in self.rooms:
            return list(self.rooms[room_id].keys())
        return []

manager = RoomManager()

@app.websocket("/ws/rooms/{room_id}")
async def websocket_endpoint(
    websocket: WebSocket, 
    room_id: str, 
    username: str = Query(None)
):
    if not username or not username.strip():
        await websocket.close(code=1008)
        return

    await manager.connect(room_id, username, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            if "text" in data:
                text = data["text"]
                if len(text) > 300:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long"
                    })
                else:
                    await manager.broadcast(room_id, {
                        "type": "message",
                        "room_id": room_id,
                        "username": username,
                        "text": text
                    })
    except WebSocketDisconnect:
        manager.disconnect(room_id, username)
        await manager.broadcast(room_id, {
            "type": "message",
            "room_id": room_id,
            "username": "system",
            "text": f"{username} left the room"
        })

@app.get("/rooms/{room_id}/users", response_model=RoomInfo)
def get_room_users(room_id: str):
    users = manager.get_users(room_id)
    return RoomInfo(room_id=room_id, users=users)

# Include Routers
app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from datetime import datetime

from auth import SECRET_KEY, ALGORITHM, get_db, get_current_user
from models import User, Message
from schemas import MessageOut

router = APIRouter(tags=["chat"])

# ---------- WebSocket 管理器 ----------
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict[int, WebSocket] = {}  # user_id -> websocket

    async def connect(self, user_id: int, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[user_id] = websocket

    def disconnect(self, user_id: int):
        self.active_connections.pop(user_id, None)

    async def send_personal_message(self, sender_id: int, receiver_id: int, content: str, db: Session):
        # 存储到数据库
        msg = Message(sender_id=sender_id, receiver_id=receiver_id, content=content)
        db.add(msg)
        db.commit()

        # 如果接收者在线，直接推送
        ws = self.active_connections.get(receiver_id)
        if ws:
            await ws.send_text(f"{sender_id}:{content}")

manager = ConnectionManager()

# ---------- 工具：从 token 解析用户 ----------
async def get_user_from_token(token: str, db: Session):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            return None
    except JWTError:
        return None
    return db.query(User).filter(User.username == username).first()

# ---------- 统一 WebSocket 端点 ----------
@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(None),
    db: Session = Depends(get_db)
):
    if not token:
        await websocket.close(code=4001)
        return
    user = await get_user_from_token(token, db)
    if not user:
        await websocket.close(code=4002)
        return

    await manager.connect(user.id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # 协议：public|消息内容  或  private|好友ID|消息内容
            parts = data.split("|", 2)
            if parts[0] == "public" and len(parts) >= 2:
                # 广播公共消息
                for uid, ws in manager.active_connections.items():
                    await ws.send_text(f"public:{user.nickname or user.username}:{parts[1]}")
            elif parts[0] == "private" and len(parts) >= 3:
                friend_id = int(parts[1])
                content = parts[2]
                await manager.send_personal_message(user.id, friend_id, content, db)
    except WebSocketDisconnect:
        manager.disconnect(user.id)

# ---------- REST 历史消息接口 ----------
@router.get("/history/{friend_id}", response_model=list[MessageOut])
def get_history(
    friend_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)   # ✅ 正确用法
):
    msgs = db.query(Message).filter(
        ((Message.sender_id == current_user.id) & (Message.receiver_id == friend_id)) |
        ((Message.sender_id == friend_id) & (Message.receiver_id == current_user.id))
    ).order_by(Message.created_at.asc()).all()
    return msgs
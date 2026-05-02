from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# السماح للواجهة الأمامية (Vercel) بالاتصال
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # في الإنتاج ضع رابط Vercel الخاص بك
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str, sender_type: str):
        # إرسال الرسالة لجميع المتصلين
        for connection in self.active_connections:
            await connection.send_json({"sender": sender_type, "text": message})

manager = ConnectionManager()

@app.get("/")
def read_root():
    return {"message": "Advanced Comm App Backend is running!"}

@app.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # هنا يمكن التحقق من الـ JWT لتحديد ما إذا كان المستخدم مشرفاً أم لا
            # لإثبات المفهوم، سنعتبر所有人 مستخدم عادي
            await manager.broadcast(data, "مستخدم")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast("مستخدم غادر المحادثة", "نظام")
from fastapi import APIRouter, WebSocket
from app.database import SessionLocal
from app import crud
import asyncio
from datetime import datetime

router = APIRouter()

def get_db():
    """
      Funkcja do połączenia z bazą danych
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.websocket("/ws/status")
async def websocket_status(websocket: WebSocket):
    """Zwraca aktualny stan serwera"""
    await websocket.accept()
    db = next(get_db())

    try:
        while True:
            products = crud.get_products(db)
            products_count = sum(p.quantity for p in products)
            data = {
                "server_time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
                "products_count": products_count
            }
            await websocket.send_json(data)
            await asyncio.sleep(2)
    except Exception as e:
        print("WebSocket disconnected:", e)
        await websocket.close()

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.routers.tilda import router as tilda_router
from src.routers.amo import router as amo_router
from src.amoCrm.run import init_amocrm
from contextlib import asynccontextmanager
from src.amoCrm.dispatcher import inspect_contact_full
from src.amoCrm.chat_relay import send_message_to_amo, link_chat_to_contact
@asynccontextmanager
async def lifespan(app: FastAPI):
    init_amocrm()
    yield

app = FastAPI(title="Tilda AmoCRM API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "X-Requested-With"],
)

api_router = APIRouter(prefix="/api")
api_router.include_router(tilda_router)
api_router.include_router(amo_router)

app.include_router(api_router)

@app.get("/health")
async def health_check():
    # Тестовая привязка чата к контакту 51475353
    link_chat_to_contact(contact_id=51475353, conversation_id="6571340755")
    inspect_contact_full(contact_id=51475353)
    return {"status": "ok", "message": "Chat linked for contact 51475353"}
@app.get("/test-msg")
async def test_message():
    success = send_message_to_amo(
        sender_id="test_user_python",
        sender_name="Python Tester",
        message_text="Привет из Python кода! Это тестовое сообщение.",
        conversation_id="6571340755"
    )
    return {"status": "success" if success else "failed"}

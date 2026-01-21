from fastapi import APIRouter
from src.schemas.get_schemas import TildaFormReceive
from src.amoCrm.dispatcher import create_contact_and_lead

router = APIRouter(tags=["Обработка Tilda формы"])

@router.post(
    "/tilda/form",
    summary="Передача данных формы",
)
async def mark_workout_done(
    payload: TildaFormReceive,
) -> str:
    c, l = create_contact_and_lead(payload)
    return f"https://t.me/aw_tilda_bot?start=c{c.id}"
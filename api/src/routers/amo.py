from fastapi import APIRouter
from src.schemas.get_schemas import AmoCRMReceive
from src.amoCrm.dispatcher import create_contact_and_lead

router = APIRouter(tags=["Обработка AmoCRM формы"])

@router.get(
    "/amo/form",
    summary="Передача данных amoCRM",
)
async def mark_workout_done(
    payload: AmoCRMReceive,
) -> dict:
    print(payload.contact_id)
    print(payload.lead_id)
    print(payload.message_text)
    return {"status": "ok"}
import asyncio
import os
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from . import texts as UM
from src.keyboards.reply import removeReply, ASK_BUTTONS, phone_kb
from src.utils.filters import TextFilter, isContact
from src.utils.states import UserStates
from api.src.amoCrm.dispatcher import create_contact_and_lead, TelegramFormReceive
from api.src.amoCrm.chat_relay import send_message_to_amo

router = Router(name=__file__)

RETAIL_PIPLINE_ID = 1120480
RETAIL_STATUS_ID = 19520125
DECORATION_PIPLINE_ID = 3490618
DECORATION_STATUS_ID = 34542139

@router.message(UserStates.entry_purpose, TextFilter([ASK_BUTTONS[0]]))
async def handle_message(msg: Message, state: FSMContext):
    """Обработка кнопки 'Интернет-магазин'."""
    await state.set_state(UserStates.entry_contact)
    await state.update_data(pipeline_id=RETAIL_PIPLINE_ID, status_id=RETAIL_STATUS_ID)
    await msg.answer(
        text=UM.contactText,
        reply_markup=await phone_kb()
    )

@router.message(UserStates.entry_purpose, TextFilter([ASK_BUTTONS[1]]))
async def handle_message(msg: Message, state: FSMContext):
    """Обработка кнопки 'Отделка парной'"""
    await state.set_state(UserStates.entry_contact)
    await state.update_data(pipeline_id=DECORATION_PIPLINE_ID, status_id=DECORATION_STATUS_ID)
    await msg.answer(
        text=UM.contactText,
        reply_markup=await phone_kb()
    )

@router.message(UserStates.entry_contact, isContact())
async def handle_entry_contact(msg: Message, state: FSMContext):
    """Обработка введённой ссылки на Google Sheets."""
    await state.set_state(UserStates.entry_question)
    phone = msg.contact.phone_number
    await state.update_data(phone=phone)
    data = await state.get_data()
    create_contact_and_lead(TelegramFormReceive(
        name=msg.from_user.first_name,
        phone=phone,
        pipeline_id=data["pipeline_id"],
        status_id=data["status_id"],
        roistat_visit=data["roistat_visit"],
        tg_username=msg.from_user.username,
        tg_id=msg.from_user.id
    ))
    await msg.answer(
        text=UM.helpText,
        reply_markup=removeReply
    )
@router.message(UserStates.entry_question)
async def handle_entry_question(msg: Message, state: FSMContext):
    """Обработка вопроса пользователя после ввода контакта."""
    await state.set_state(UserStates.usual)
    if msg.text:
        send_message_to_amo(
            sender_id=msg.from_user.id,
            sender_name=msg.from_user.full_name,
            message_text=msg.text,
            conversation_id=msg.from_user.id
        )
    await msg.answer(text="Ваш вопрос передан менеджеру. Мы скоро ответим вам здесь!")

@router.message(UserStates.usual)
async def handle_usual_message(msg: Message):
    """Пересылка обычных сообщений в AmoCRM."""
    if msg.text:
        send_message_to_amo(
            sender_id=msg.from_user.id,
            sender_name=msg.from_user.full_name,
            message_text=msg.text,
            conversation_id=msg.from_user.id
        )

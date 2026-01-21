from aiogram import Router
from aiogram.types import Message
from aiogram.filters import CommandStart, CommandObject
from aiogram.fsm.context import FSMContext

from .texts import welcomeText
from src.keyboards.reply import ask_kb
from src.utils.states import UserStates

router = Router(name=__file__)


@router.message(CommandStart(deep_link=True))
async def cmd_start(message: Message, command: CommandObject, state: FSMContext):
    start_payload = command.args
    if start_payload:
        await state.update_data(roistat_visit=start_payload)
    await state.set_state(UserStates.entry_purpose)
    await message.answer(welcomeText, reply_markup=await ask_kb())

from aiogram.fsm.state import StatesGroup, State


class UserStates(StatesGroup):
    usual = State()
    banned = State()

    entry_purpose = State()
    entry_question = State()
    entry_contact = State()
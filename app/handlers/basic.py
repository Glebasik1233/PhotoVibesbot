from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from app.database import add_user, get_user

router = Router()


@router.message(Command("start"))
async def cmd_start(message: Message) -> None:
    if message.from_user is None:
        return

    user = message.from_user
    await add_user(user.id, user.username)
    db_user = await get_user(user.id)
    generations_left = db_user["generations_left"] if db_user else 2

    await message.answer(
        "Welcome to <b>RetroVibe AI</b>!\n\n"
        "I turn your selfies into 90s/PS1-style retro photos.\n\n"
        f"You have <b>{generations_left}</b> free generation(s) left."
    )


@router.message(Command("help"))
async def cmd_help(message: Message) -> None:
    await message.answer("Send a clear selfie to start the transformation.")

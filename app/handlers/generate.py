from __future__ import annotations

import logging

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from app.database import decrement_generation, get_user
from app.services.ai_generator import GenerationError, generate_retro_avatar

logger = logging.getLogger(__name__)

router = Router()

STYLES: dict[str, str] = {
    "style_90s_yearbook": "90s Yearbook",
    "style_ps1_game": "PS1 Game",
    "style_retro_anime": "Retro Anime",
}


class GenerateStates(StatesGroup):
    choose_style = State()
    processing = State()


def _style_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=label, callback_data=cb)]
            for cb, label in STYLES.items()
        ]
    )


async def _get_photo_url(bot: Bot, file_id: str) -> str:
    """Resolve a Telegram file_id to a publicly accessible download URL."""
    file = await bot.get_file(file_id)
    return f"https://api.telegram.org/file/bot{bot.token}/{file.file_path}"


@router.message(F.photo)
async def on_photo(message: Message, state: FSMContext) -> None:
    if message.from_user is None:
        return

    user = await get_user(message.from_user.id)
    if user is None or user["generations_left"] <= 0:
        await message.answer(
            "You've used all your free generations.\n"
            "Upgrade to <b>Premium</b> to keep creating!"
        )
        return

    # Telegram sends multiple resolutions; take the highest quality.
    photo_file_id = message.photo[-1].file_id

    await state.update_data(photo_file_id=photo_file_id)
    await state.set_state(GenerateStates.choose_style)
    await message.answer("Choose a style:", reply_markup=_style_keyboard())


@router.callback_query(
    GenerateStates.choose_style,
    F.data.in_(STYLES),
)
async def on_style_chosen(callback: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    await callback.answer()

    style_key = callback.data
    style_label = STYLES[style_key]
    data = await state.get_data()
    photo_file_id: str = data["photo_file_id"]

    await state.set_state(GenerateStates.processing)
    processing_msg = await callback.message.edit_text(
        f"Processing your photo in <b>{style_label}</b> style… Please wait ⏳"
    )

    async def update_status(text: str):
        try:
            await processing_msg.edit_text(f"⏳ {text}")
        except Exception:
            pass  # Ignore message not modified errors

    try:
        photo_url = await _get_photo_url(bot, photo_file_id)
        result_bytes = await generate_retro_avatar(
            photo_url, 
            style_label, 
            status_callback=update_status
        )
    except GenerationError as exc:
        logger.warning("Generation failed for user %d: %s", callback.from_user.id, exc)
        await callback.message.edit_text(
            f"⚠️ {exc}\n\nSend another photo to try again."
        )
        await state.clear()
        return

    # Deduct only after successful generation.
    await decrement_generation(callback.from_user.id)

    await bot.send_photo(
        chat_id=callback.from_user.id,
        photo=BufferedInputFile(result_bytes, filename="result.png"),
        caption=f"Here's your <b>{style_label}</b> transformation ✨",
    )
    await state.clear()

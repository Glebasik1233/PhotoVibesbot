import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from app.config import BOT_TOKEN
from app.database import init_db
from app.handlers.basic import router as basic_router
from app.handlers.generate import router as generate_router

logging.basicConfig(level=logging.INFO, stream=sys.stdout)
logger = logging.getLogger(__name__)


async def main() -> None:
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN is not set")
        sys.exit(1)


    await init_db()

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.include_router(basic_router)
    dp.include_router(generate_router)

    logger.info("RetroVibe AI Bot started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

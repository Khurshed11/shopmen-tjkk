import asyncio
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from app.core.config import settings

router = Router()

@router.message(CommandStart())
async def start(message: Message):
    if not settings.telegram_bot_token:
        await message.answer("Магазин пока настраивается.")
        return
    # Replace MINI_APP_URL in the environment before publishing the bot.
    from os import getenv
    url = getenv("MINI_APP_URL", "https://example.com")
    keyboard = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🛍 Открыть магазин", web_app=WebAppInfo(url=url))]])
    await message.answer("Добро пожаловать в Fashion Store!\nВыберите одежду и оформите заказ прямо здесь.", reply_markup=keyboard)

@router.message(Command("help"))
async def help_command(message: Message):
    await message.answer("Используйте кнопку «Открыть магазин», чтобы посмотреть каталог. По вопросам заказа обратитесь в поддержку магазина.")

async def main():
    if not settings.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not configured")
    bot = Bot(settings.telegram_bot_token)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

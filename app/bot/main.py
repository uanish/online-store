import asyncio
from app.config import bot, dp
from app.db.database import init_db
from app.bot.routers.main_router import main_router
from aiogram.types import BotCommand, BotCommandScopeDefault


async def set_commands():
    user_commands = [
        BotCommand(command="start", description="▶️ Старт"),
    ]
    await bot.set_my_commands(user_commands, scope=BotCommandScopeDefault())


async def init_commands():
    try:
        await set_commands()
    except:
        pass


async def start_bot():
    await init_db()
    dp.include_router(main_router)
    dp.startup.register(init_commands)

    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(start_bot())

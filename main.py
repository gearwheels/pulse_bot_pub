
import sys
import os

from aiohttp import web
import loguru
from loguru import logger

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application


from dotenv import load_dotenv
dotenv_tg = os.path.join(os.path.dirname(__file__), 'settings', '.envtg')
if os.path.exists(dotenv_tg):
    load_dotenv(dotenv_tg)

dotenv_iiko = os.path.join(os.path.dirname(__file__), 'settings', '.enviiko')
if os.path.exists(dotenv_iiko):
    load_dotenv(dotenv_iiko)


from middlewares.db import DatabaseMiddlewareWithCommit, DatabaseMiddlewareWithoutCommit

from database.engine import create_db, drop_db, session_maker

from handlers.user_private import user_private_router
from handlers.user_group import user_group_router
from handlers.admin_private import admin_router

# Webserver settings
# bind localhost only to prevent any external access
WEB_SERVER_HOST = os.getenv("WEB_SERVER_HOST")
# Port for incoming request from reverse proxy. Should be any available port
WEB_SERVER_PORT = int(os.getenv("WEB_SERVER_PORT"))

# Path to webhook route, on which Telegram will send requests
WEBHOOK_PATH = os.getenv("WEBHOOK_PATH")
# Secret key to validate requests from Telegram (optional)
# WEBHOOK_SECRET = "my-secret"
# Base URL for webhook will be used to generate webhook URL for Telegram,
# in this example it is used public DNS with HTTPS support
BASE_WEBHOOK_URL = os.getenv("BASE_WEBHOOK_URL")


bot = Bot(token=os.getenv("TG_BOT_TOKEN"), default=DefaultBotProperties(parse_mode=ParseMode.HTML))
bot.my_admins_list = ["358929773"]

dp = Dispatcher()

dp.include_router(user_private_router)
dp.include_router(user_group_router)
dp.include_router(admin_router)


async def on_startup(bot):
    # If you have a self-signed SSL certificate, then you will need to send a public
    # certificate to Telegram
    await bot.set_webhook(f"{BASE_WEBHOOK_URL}{WEBHOOK_PATH}") # , secret_token=WEBHOOK_SECRET
    # await drop_db()
    # await create_db()
    await bot.send_message(chat_id=bot.my_admins_list[0], text='bot inactive')


async def on_shutdown(bot):
    print('бот лег')
    await bot.send_message(chat_id=bot.my_admins_list[0], text='бот лег')


@logger.catch
def main():
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    dp.update.middleware(DatabaseMiddlewareWithCommit())
    dp.update.middleware(DatabaseMiddlewareWithoutCommit())

    # Create aiohttp.web.Application instance
    app = web.Application()

    # Create an instance of request handler,
    # aiogram has few implementations for different cases of usage
    # In this example we use SimpleRequestHandler which is designed to handle simple cases
    webhook_requests_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot,
    ) # , secret_token=WEBHOOK_SECRET
    # Register webhook handler on application
    webhook_requests_handler.register(app, path=WEBHOOK_PATH)

    # Mount dispatcher startup and shutdown hooks to aiohttp application
    setup_application(app, dp, bot=bot)

    # And finally start webserver
    web.run_app(app, host=WEB_SERVER_HOST, port=WEB_SERVER_PORT)


if __name__ == "__main__":
    # logging.basicConfig(level=logging.INFO, stream=sys.stdout)

    # logger.add("log_debug_sell.json", format="{time} {level} {file} {line} {message}",
    #            level="SUCCESS", rotation="10 MB", retention="4 week", compression="zip", serialize=True, enqueue=True, backtrace=True, diagnose=True)

    logger.add("log_info.json", format="{time} {level} {message}",
               level="INFO", rotation="10 MB", retention="3 week", compression="zip", serialize=True, enqueue=True)

    logger.add("log_error.json", format="{time} {level} {file} {line} {message}",
               level="ERROR", rotation="10 MB", retention="4 week", compression="zip", serialize=True, enqueue=True, backtrace=True, diagnose=True)

    try:
        main()
    except Exception as e:
        print(f"ERROR: BOT DOWN \n {e}")

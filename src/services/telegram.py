from telegram import Bot
from dotenv import load_dotenv
from os import getenv
import asyncio
import traceback

load_dotenv()

dev = int(getenv("DEV"))
online = int(getenv("TELEGRAM_ONLINE"))
telegram_token = getenv("TELEGRAM_TOKEN")
telegram_group_id = int(getenv("TELEGRAM_GROUP_ID"))
telegram_group_dev_id = int(getenv("TELEGRAM_DEV_GROUP_ID"))


def sendMessage(text: str):
    try:
        if not telegram_token or not online:
            return

        bot = Bot(telegram_token)
        loop = asyncio.get_event_loop()

        loop.run_until_complete(
            bot.send_message(
                chat_id=telegram_group_dev_id if dev else telegram_group_id, text=text
            )
        )
    except:
        sendDevMessage("Não foi possível enviar mensagem no telegram.")


def sendDevMessage(text: str):
    try:
        if not telegram_token or not online:
            return

        bot = Bot(telegram_token)
        loop = asyncio.get_event_loop()

        loop.run_until_complete(
            bot.send_message(chat_id=telegram_group_dev_id, text=text)
        )
    except:
        print("Não foi possível mandar mensagem no telegram")

# from telegram import Bot
# from dotenv import load_dotenv
# from os import getenv
# import asyncio
# import traceback

# load_dotenv()

# dev = int(getenv("DEV") or 0)
# online = int(getenv("TELEGRAM_ONLINE") or 0)
# telegram_token = getenv("TELEGRAM_TOKEN")
# telegram_group_id = int(getenv("TELEGRAM_GROUP_ID") or 0)
# telegram_group_dev_id = int(getenv("TELEGRAM_DEV_GROUP_ID") or 0)

# async def _async_send(chat_id, text):
#     """Função interna para envio assíncrono."""
#     bot = Bot(token=telegram_token)
#     async with bot:
#         await bot.send_message(chat_id=chat_id, text=text)

# def _run_async(coro):
#     """Gerenciador inteligente de loop assíncrono."""
#     try:
#         loop = asyncio.get_event_loop()
#         if loop.is_running():
#             # Se o loop já está rodando, criamos uma tarefa nele
#             loop.create_task(coro)
#         else:
#             loop.run_until_complete(coro)
#     except RuntimeError:
#         # Se não houver um loop, usamos o run moderno
#         asyncio.run(coro)

# def sendMessage(text: str):
#     try:
#         if not telegram_token or not online:
#             return
#         chat_target = telegram_group_dev_id if dev else telegram_group_id
#         _run_async(_async_send(chat_target, text))
#     except Exception:
#         print(f"Erro ao enviar mensagem: {traceback.format_exc()}")

# def sendDevMessage(text: str):
#     try:
#         if not telegram_token or not online:
#             return
#         _run_async(_async_send(telegram_group_dev_id, text))
#     except Exception:
#         print(f"Erro ao enviar mensagem DEV: {traceback.format_exc()}")
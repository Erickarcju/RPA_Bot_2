from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv
from os import getenv, remove, path, getcwd, getlogin
import pyautogui
from datetime import datetime
import traceback
import subprocess
import psutil

load_dotenv()

telegram_token = getenv("TELEGRAM_TOKEN")
TELEGRAM_DEV_GROUP_ID = int(getenv("TELEGRAM_DEV_GROUP_ID"))
TELEGRAM_COMMAND_PRINT = getenv("TELEGRAM_COMMAND_PRINT")
TELEGRAM_COMMAND_RESTART = getenv('TELEGRAM_COMMAND_RESTART')
program_path = 'execucao_main_.py'

def close_powershell():
    # Itera sobre todos os processos ativos
    for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'exe']):
        try:
            # Verifica se o processo é um script Python
            if (proc.info['name'] == 'python.exe' or proc.info['name'] == 'python') and getlogin() in proc.info.get('exe'):
                # Verifica se o script em execução é o script desejado
                if program_path in proc.info['cmdline']:
                    # Encerra o processo
                    proc.terminate()
                    print(f"Processo {program_path} encerrado.")
        except:
            pass

async def sendImage(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not telegram_token:
        return

    try:
        if update.message.chat_id == TELEGRAM_DEV_GROUP_ID:
            source = path.join(
                getcwd(), "tmp", f"print-{int(datetime.now().timestamp())}.jpg"
            )
            pyautogui.screenshot(source)
            await update.message.reply_photo(photo=open(source, "rb"))
            remove(source)
    except Exception:
        traceback.print_exc()
        pass

async def restart(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:

    if not telegram_token:
        return

    if update.message.chat_id == TELEGRAM_DEV_GROUP_ID and update.message.text == "/restart4@rpa_fiscal_tela_1_4_bot":
        close_powershell()
        subprocess.run(['powershell', '-Command', f'Start-Process powershell -ArgumentList "python {program_path}"'])

app = ApplicationBuilder().token(telegram_token).build()
app.add_handler(CommandHandler(TELEGRAM_COMMAND_PRINT or "print4", sendImage))
app.add_handler(CommandHandler(TELEGRAM_COMMAND_RESTART or "restart4", restart))

try:
    print("Telegram Online")
    app.run_polling(drop_pending_updates=True)
except KeyboardInterrupt:
    app.stop()
    exit()

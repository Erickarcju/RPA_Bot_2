from pywinauto import Application
from pywinauto.keyboard import send_keys
from time import sleep
from dotenv import load_dotenv
from os import getenv

from src.utils.close_c5 import close_c5

# CARREGAR VARIÁVEIS AMBIENTES
load_dotenv()


def open_c5():
    DEV = int(getenv("DEV")) or False
    user = getenv("USER_C5") or ""
    password = getenv("PASS_C5") or ""

    if DEV:
        program = Application().connect(path="mstsc.exe")
        window = program.window(title_re="10.1.0.28")#"homologação"
        window.set_focus()
        sleep(5)
    else:
        # Confirmar se fechou
        close_c5()

        print("Abrindo C5...")

        program = Application().start("C:\C5Client\Comercial\Recebimento.exe")
        window = program.window()
        window.set_focus()
        sleep(3)

        # PREENCHER USUÁRIO
        send_keys(user)
        sleep(0.5)

        send_keys("{TAB}")
        sleep(0.5)

        # PREENCHER SENHA
        send_keys(password)
        sleep(0.5)

        send_keys("{TAB}")
        sleep(0.5)

        # SELECIONAR FILIAL
        [send_keys("{UP}") for rep in range(0, 100)]
        send_keys("{TAB}")
        sleep(0.5)

        # Acessa o Módulo Recebimento do c5
        send_keys("{ENTER}")
        sleep(2)

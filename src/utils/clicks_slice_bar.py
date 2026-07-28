import pyautogui
from time import sleep
from dotenv import load_dotenv
from os import getenv
from src.utils.times import load_times
from src.utils.load_images import load_images
import src.services.telegram as telegram

load_dotenv()

primary_click = getenv("PRIMARY_CLICK") or "left"
times = load_times()
images = load_images()
pyautogui.useImageNotFoundException(False)

# x,y posição barra vertical c5
position_slice_bar_vertical = (0,0)


def click_down_vertical():
    # COMANDO PARA ARRASTAR O SLICE BAR VERTICAL - final da pág
    pyautogui.moveTo(position_slice_bar_vertical)
    pyautogui.click(button=primary_click)
    pyautogui.dragTo(position_slice_bar_vertical[0], 600, duration= 1, button=primary_click)
    sleep(times["normal"])

def click_up_vertical():
    # COMANDO PARA ARRASTAR O SLICE BAR VERTICAL - inicio da pág
    pyautogui.moveTo(position_slice_bar_vertical[0], 400)
    pyautogui.click(button=primary_click)
    pyautogui.dragTo(position_slice_bar_vertical[0], 100, duration= 1, button=primary_click)
    sleep(times["normal"])

def click_right_horizontal():
    # x,y posição barra horizontal c5
    position_slice_bar_horizontal_inicial_ida = pyautogui.locateCenterOnScreen(images['barra_rolagem_horizontal_inicial_ida'])
    position_slice_bar_horizontal_final_ida = pyautogui.locateCenterOnScreen(images['barra_rolagem_horizontal_final_ida'])
    # COMANDO PARA ARRASTAR O SLICE BAR HORIZONTAL - FINAL DA PAG
    pyautogui.moveTo(position_slice_bar_horizontal_inicial_ida[0], position_slice_bar_horizontal_inicial_ida[1])
    pyautogui.click(button=primary_click)
    pyautogui.dragTo(position_slice_bar_horizontal_final_ida[0], position_slice_bar_horizontal_final_ida[1], duration= 1, button=primary_click)
    sleep(times["normal"])

def click_left_horizontal():
    # x,y posição barra horizontal c5
    position_slice_bar_horizontal_inicial_volta = pyautogui.locateCenterOnScreen(images['barra_rolagem_horizontal_inicial_volta'])
    position_slice_bar_horizontal_final_volta = pyautogui.locateCenterOnScreen(images['ajuste_tamanho'])
    if not position_slice_bar_horizontal_final_volta:
        pass
        return
    # COMANDO PARA ARRASTAR O SLICE BAR HORIZONTAL - INICIO DA PAG
    pyautogui.moveTo(position_slice_bar_horizontal_final_volta[0]-4, position_slice_bar_horizontal_final_volta[1])
    # pyautogui.click(button=primary_click)
    pyautogui.dragTo(-50,position_slice_bar_horizontal_final_volta[1], duration= 2, button=primary_click)
    sleep(times["normal"])
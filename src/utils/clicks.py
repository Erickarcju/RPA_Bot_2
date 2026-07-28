import pyautogui
from time import sleep
from dotenv import load_dotenv
from os import getenv
from src.utils.times import load_times

load_dotenv()

primary_click = getenv("PRIMARY_CLICK") or "left"
times = load_times()


def click_on_center(image_path, confidence=0.85, clicks=1):
    loc = pyautogui.locateCenterOnScreen(image_path, confidence=confidence)
    sleep(times["fast"])
    pyautogui.moveTo(loc, duration=0.1)
    sleep(times["fast"])
    pyautogui.click(button=primary_click, clicks=clicks)
    sleep(times["fast"])


def click_by_position(x, y, clicks=1):
    pyautogui.moveTo(x, y, duration=0.1)
    sleep(times["fast"])
    pyautogui.click(button=primary_click, clicks=clicks)
    sleep(times["fast"])

import psutil


def close_c5():
    for proc in psutil.process_iter():
        if "Recebimento" in proc.name():
            try:
                proc.kill()
            except:
                pass

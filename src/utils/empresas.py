from dotenv import load_dotenv
from os import getenv
from pandas import read_csv


load_dotenv()

def get_nro_empresas():
    empresas = list(
        read_csv("lista_empresa.csv")["0"]
    )
    # empresas = getenv("EMPRESAS").split(",")
    if len(empresas) == 0:
        return []

    return empresas

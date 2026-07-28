from src.database.connect import connect
from pandas import read_sql
from dotenv import load_dotenv
from os import getenv

load_dotenv()


def seq_usuario(informacao_requerida: list):
    usuario = getenv("USER_C5")

    cnxn = connect()

    query = f"""

        SELECT SEQUSUARIO, NIVEL FROM CONSINCO.GE_USUARIO
        WHERE 1=1
        AND CODUSUARIO = '{usuario}'

        """

    sequsuario = read_sql(query, cnxn)

    df_saida = sequsuario[informacao_requerida].values[0]

    return df_saida

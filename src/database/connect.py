from dotenv import load_dotenv
from os import getenv
import cx_Oracle as cx
from sqlalchemy import create_engine

load_dotenv()


def connect():
    oracle_client = getenv("ORACLE_CLIENT")

    try:
        if not (cx.clientversion()):
            cx.init_oracle_client(lib_dir=oracle_client)
    except:
        cx.init_oracle_client(lib_dir=oracle_client)

    oracle_url = getenv("ORACLE_URL")

    return cx.connect(oracle_url)

from src.database.connect import connect
from pandas import read_sql
from src.database.consulta_detalhes_nota import consulta_detalhes_nota


def cgos_deposito_fechado() -> tuple:
    cnxn = connect()

    query = """

    SELECT 
        CODGERALOPER  
    FROM MAX_CODGERALOPER mc 
    WHERE 1=1
    AND (UPPER(DESCRICAO) LIKE '%FECHADO%')

    """

    cgos_deposito_fechado = read_sql(query, cnxn)

    cgos_deposito_fechado_tuple = tuple(cgos_deposito_fechado["CODGERALOPER"])

    return cgos_deposito_fechado_tuple


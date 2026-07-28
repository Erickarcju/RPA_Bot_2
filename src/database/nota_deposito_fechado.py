from src.database.connect import connect
from pandas import read_sql
from src.database.consulta_detalhes_nota import consulta_detalhes_nota


def nota_deposito_fechado(chave_nota_consulta: int) -> int:
    cnxn = connect()

    query = f"""

    SELECT 
    DISTINCT 
    SUBSTR(upper(INFCOMPLEMENTARES), INSTR(upper(INFCOMPLEMENTARES), 'FECH') -10, 18) DESCRICAO_NOTA
    FROM CONSINCO.MRLV_NFEIMPORTACAO A
    WHERE 1=1
    AND (upper(INFCOMPLEMENTARES) LIKE '%FECH%' AND (upper(INFCOMPLEMENTARES) LIKE '%DEP%' OR upper(INFCOMPLEMENTARES) LIKE '%DP%'))
    AND CHAVEACESSO = {chave_nota_consulta}

    """

    nota_deposito_fechado = read_sql(query, cnxn)

    if nota_deposito_fechado.shape[0] >= 1:
        existe_nota_deposito_fechado = 1

    else: 
        existe_nota_deposito_fechado = 0

    return existe_nota_deposito_fechado

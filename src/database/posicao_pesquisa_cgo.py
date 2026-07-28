from src.database.connect import connect
from pandas import read_sql
from src.database.seq_usuario import seq_usuario


def posicao_pesquisa_cgo(cgo_escolhido: int) -> int:
    if cgo_escolhido == 0:
        return 0


    cnxn = connect()

    usuario, nivel = seq_usuario(["SEQUSUARIO", "NIVEL"])
    query = f"""

    SELECT CODGERALOPER 
    FROM CONSINCO.MAX_CODGERALOPER
    WHERE TIPCGO = 'E' 
    AND TIPRECEBPEDIDO = 'P' 
    AND STATUS = 'A'  
    AND TIPUSO IN ('R', 'E')
    AND CONSINCO.pkg_segpermissao.SegurancaGEUsuarioPerm({usuario}, DECODE('L', 'N', '1', '1'), 'MAX_CODGERALOPER',CODGERALOPER, {nivel}, 'S') = 1
    ORDER BY CODGERALOPER

    """

    base_cgo = read_sql(query, cnxn)

    return base_cgo[base_cgo["CODGERALOPER"] == cgo_escolhido].index.item()
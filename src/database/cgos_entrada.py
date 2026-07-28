from src.database.connect import connect
from pandas import read_sql
from src.database.consulta_detalhes_nota import consulta_detalhes_nota


def cgos_entrada(chave_nota_consulta: int) -> int:
    cnxn = connect()

    seqpessoa, nroempresa = consulta_detalhes_nota(
        chave_nota_consulta, ["SEQPESSOA", "NROEMPRESA"]
    )

    query = """

    SELECT 

        CODGERALOPER

    FROM MAX_CODGERALOPER
    WHERE 1=1
    AND STATUS = 'A'
    AND TIPDOCFISCAL IN ('C', 'S')
    AND TIPCGO = 'E'
    AND TIPRECEBPEDIDO = 'P' 
    AND TIPUSO IN ('R', 'E')

    """

    cgo_disp = read_sql(query, cnxn)

    cgos_disponiveis = tuple(cgo_disp["CODGERALOPER"])

    consulta_ultimos_cgo = f"""

    SELECT 

        CGO, 
        COUNT(*) QUANTIDADE

    FROM 
    CONSINCODW.BARVM_CONF_ENTRADA_SAIDA
    WHERE 1=1
    AND CGO IN {cgos_disponiveis}
    AND SEQPESSOADOC IN {seqpessoa}
    {'AND NROEMPRESA <> 1' if nroempresa > 100 else 'AND NROEMPRESA = 1'}
    GROUP BY CGO
    ORDER BY 2 DESC

    """

    cgo = read_sql(consulta_ultimos_cgo, cnxn)

    if cgo.shape[0] == 0:
        cgo_escolhido = 0

    else:
        cgo_escolhido = cgo[cgo["QUANTIDADE"] == cgo["QUANTIDADE"].max()]["CGO"][0]

    return cgo_escolhido

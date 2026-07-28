from src.database.connect import connect
from pandas import read_sql
from src.database.consulta_cadastro_fornecedor import consulta_cadastro_fornecedor


def consulta_nro_pedido(chave_nota_consulta: int, nroempresa: int, nropedido: int):
    cnxn = connect()

    if nroempresa in (203,205):
        query = f"""

        SELECT 
            NROPEDIDOSUPRIM,
            PZOPAGAMENTO,
            DTAEMISSAO,
            SEQPRODUTO,
            QTDEMBALAGEM,
            EMBALAGEM,
            QTDSOLICITADA,
            VLRSOLICITADO,
            VLRUNITARIO,
            QTDSALDOTOTAL,
            VLRSALDO,
            CODGERALOPER

        FROM CONSINCO.MACV_PSITEMRECEBER
        WHERE 1=1
        AND SEQFORNECEDOR in {consulta_cadastro_fornecedor(chave_nota_consulta)}
        AND NROEMPRESA = {nroempresa}
        AND SITUACAOQTDE = 'P'
        AND (QTDSALDO - QTDTRANSITO) > 0
        AND TIPPEDIDOSUPRIM = 'C'
        AND NROPEDIDOSUPRIM = {nropedido}
        AND CODGERALOPER NOT IN (8, 223)
        """
    else:
        query = f"""

        SELECT 
            NROPEDIDOSUPRIM,
            PZOPAGAMENTO,
            DTAEMISSAO,
            SEQPRODUTO,
            QTDEMBALAGEM,
            EMBALAGEM,
            QTDSOLICITADA,
            VLRSOLICITADO,
            VLRUNITARIO,
            QTDSALDOTOTAL,
            VLRSALDO,
            CODGERALOPER

        FROM CONSINCO.MACV_PSITEMRECEBER
        WHERE 1=1
        AND SEQFORNECEDOR in {consulta_cadastro_fornecedor(chave_nota_consulta)}
        AND NROEMPRESA = {nroempresa}
        AND SITUACAOQTDE = 'P'
        AND (QTDSALDO - QTDTRANSITO) > 0
        AND TIPPEDIDOSUPRIM = 'C'
        AND NROPEDIDOSUPRIM = {nropedido}
        AND CODGERALOPER NOT IN (8, 275, 223)
        """

    base_pedido = read_sql(query, cnxn)

    base_pedido.sort_values("DTAEMISSAO")
    
    return base_pedido
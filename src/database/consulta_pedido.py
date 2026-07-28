from src.database.connect import connect
from pandas import read_sql
from src.database.consulta_detalhes_nota import consulta_detalhes_nota
from src.database.consulta_cadastro_fornecedor import consulta_cadastro_fornecedor


def consulta_pedido(chave_nota_consulta: int, nroempresa: int):
    cnxn = connect()

    dia, mes, ano, nroempresa = consulta_detalhes_nota(
        chave_nota_consulta, ["dia", "mes", "ano", "NROEMPRESA"]
    )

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
        ---AND TO_CHAR(LAST_DAY(DTAEMISSAO), 'DD') >= dia
        AND TO_CHAR(LAST_DAY(DTAEMISSAO), 'MM') <= {mes}
        AND TO_CHAR(LAST_DAY(DTAEMISSAO), 'YYYY') <= {ano}
        AND SITUACAOQTDE = 'P'
        AND (QTDSALDO - QTDTRANSITO) > 0
        AND TIPPEDIDOSUPRIM = 'C'
        AND (CODGERALOPER IN (
            SELECT CODGERALOPER FROM MAX_CODGERALOPER 
            WHERE TIPDOCFISCAL = 'C'
            AND CODGERALOPER NOT IN (8, 223)) OR CODGERALOPER = 140) 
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
        ---AND TO_CHAR(LAST_DAY(DTAEMISSAO), 'DD') >= dia
        AND TO_CHAR(LAST_DAY(DTAEMISSAO), 'MM') <= {mes}
        AND TO_CHAR(LAST_DAY(DTAEMISSAO), 'YYYY') <= {ano}
        AND SITUACAOQTDE = 'P'
        AND (QTDSALDO - QTDTRANSITO) > 0
        AND TIPPEDIDOSUPRIM = 'C'
        AND (CODGERALOPER IN (
            SELECT CODGERALOPER FROM MAX_CODGERALOPER 
            WHERE TIPDOCFISCAL = 'C'
            AND CODGERALOPER NOT IN (8, 275, 223)) OR CODGERALOPER = 140) 
        """

    base_pedido = read_sql(query, cnxn)

    base_pedido.sort_values("DTAEMISSAO")

    return base_pedido
from src.database.connect import connect
from pandas import read_sql
from src.database.consulta_cadastro_fornecedor import consulta_cadastro_fornecedor


def get_embalagens(nro_empresa, seq_produtos: list, chave_nota):
    cnxn = connect()
    seq_pessoa = consulta_cadastro_fornecedor(chave_nota)

    query = f"""
        WITH EMBALAGENS AS (
            SELECT I.EMBALAGEM || '  ' || I.QTDEMBALAGEM EMBALAGEM, 
            N.DTAEMISSAO, 
            I.SEQPRODUTO, 
            ROW_NUMBER() OVER(PARTITION BY I.SEQPRODUTO ORDER BY N.DTAEMISSAO DESC) AS RN 
            FROM CONSINCO.MLF_NFITEM I, CONSINCO.MLF_NOTAFISCAL N
            WHERE 1=1
            AND I.SEQAUXNOTAFISCAL = N.SEQAUXNOTAFISCAL
            {f'AND I.SEQPRODUTO = {seq_produtos[0]}' if len(seq_produtos) == 1 else f'AND I.SEQPRODUTO IN {tuple(seq_produtos)}'}
            AND I.SEQPESSOA IN {seq_pessoa}
            {'AND I.NROEMPRESA <> 1' if nro_empresa > 100 else 'AND I.NROEMPRESA = 1'}
            AND I.TIPNOTAFISCAL = 'E'
        )
        SELECT DTAEMISSAO, EMBALAGEM, SEQPRODUTO FROM EMBALAGENS WHERE RN = 1
    """

    result = read_sql(query, cnxn)

    return result

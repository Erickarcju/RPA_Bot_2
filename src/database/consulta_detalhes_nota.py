from src.database.connect import connect
from pandas import read_sql


def consulta_detalhes_nota(chave_nota_consulta: int, informacao_requerida: list):
    cnxn = connect()

    query = f"""

        SELECT 

        DISTINCT

            SUBSTR(
                NROCGCCPF,
                1,
                LENGTH(
                    NROCGCCPF
                )-4
            ) CNPJ,

            SEQPESSOA,

            NROEMPRESA,

            LAST_DAY(DTAEMISSAOC5) DTAEMISSAO,

            SEQNOTAFISCAL
            
        FROM CONSINCO.MRLV_NFEIMPORTACAO

        WHERE 1=1

        AND CHAVEACESSO = {chave_nota_consulta}

    """

    base_nota = read_sql(query, cnxn)

    if base_nota.empty:
        raise Exception("Nota não encontrada")

    df_saida = base_nota.copy()

    df_saida["dia"] = df_saida["DTAEMISSAO"].dt.day
    df_saida["mes"] = df_saida["DTAEMISSAO"].dt.month 
    df_saida["ano"] = df_saida["DTAEMISSAO"].dt.year

    variaveis_saida = df_saida[informacao_requerida].values[0]

    return variaveis_saida

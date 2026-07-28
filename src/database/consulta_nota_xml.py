from src.database.connect import connect
from pandas import read_sql
from src.database.consulta_detalhes_nota import consulta_detalhes_nota


def _extrai_tipo_un(texto: str) -> str:
    inicial = texto.find("UN.:") + 5
    final = texto.find("UN.:") + 7

    texto_extraido = texto[inicial:final]

    return texto_extraido


def consulta_nota_xml(chave_nota_consulta: int):
    cnxn = connect()

    seqnotafiscal, *other = consulta_detalhes_nota(
        chave_nota_consulta, ["SEQNOTAFISCAL"]
    )

    query = f"""

    SELECT 
        SEQPRODUTO,
        CFOP,
        SUM(QTDEMBALAGEM) QTDEMBALAGEM,
        SUM(QUANTIDADE) QUANTIDADE,
        SUM(VLRPRODUTO) VLRPRODUTO,
        DADOSXML,
        UNIDADEXML,
        SEQNFITEM,
        SUM(QUANTIDADEMBXML) QUANTIDADEMBXML
            
    FROM CONSINCO.MRLV_NFEIMPORTACAOITEM
    WHERE 1=1
    AND SEQNOTAFISCAL = {seqnotafiscal}

    GROUP BY 

    SEQPRODUTO,
    CFOP,
    DADOSXML,
    UNIDADEXML,
    SEQNFITEM

    """

    base_fornecedor = read_sql(query, cnxn)

    df_saida = base_fornecedor.copy()

    df_saida["tipo_qtde_xml"] = df_saida["DADOSXML"].apply(_extrai_tipo_un)
    df_saida["qtde_solicitada"] = df_saida["QTDEMBALAGEM"] * df_saida["QUANTIDADE"]
    # df_saida["embalagem_relacionada"] = (
    #     df_saida["tipo_qtde_xml"] + "  " + df_saida["QTDEMBALAGEM"].astype(str)
    # )
    df_saida["embalagem_relacionada"] = df_saida["QTDEMBALAGEM"].astype(str)
    
    return df_saida

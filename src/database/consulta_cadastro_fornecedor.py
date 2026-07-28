from src.database.connect import connect
from pandas import read_sql
from src.database.consulta_detalhes_nota import consulta_detalhes_nota


def consulta_cadastro_fornecedor(chave_nota_consulta: int):
    cnxn = connect()

    cnpj, seqpessoa = consulta_detalhes_nota(chave_nota_consulta, ["CNPJ", "SEQPESSOA"])

    cnpj_fornecedor_inicial = cnpj + "0000"
    cnpj_fornecedor_final = cnpj + "9999"

    query = f"""

    SELECT	
    F.SEQFORNECEDOR

    FROM	
        CONSINCO.GE_PESSOA P, 
        CONSINCO.MAF_FORNECEDOR F

    WHERE P.SEQPESSOA = F.SEQFORNECEDOR
    AND P.NROCGCCPF BETWEEN {cnpj_fornecedor_inicial} AND {cnpj_fornecedor_final}         
    AND	P.FISICAJURIDICA = 'J'

    UNION

    SELECT 
        P.SEQPESSOA
    FROM 
        CONSINCO.MAF_FORNECEDOR F,
        CONSINCO.GE_PESSOARELACAO P
    WHERE P.SEQPRINCIPAL = F.SEQFORNECEDOR
    AND F.SEQFORNECEDOR = {seqpessoa}

    UNION

    SELECT
        P.SEQPRINCIPAL
    FROM
        CONSINCO.MAF_FORNECEDOR F,
        CONSINCO.GE_PESSOARELACAO P
    WHERE P.SEQPESSOA = F.SEQFORNECEDOR 
    AND F.SEQFORNECEDOR = {seqpessoa}
        
    UNION

    SELECT
        P.SEQPESSOA
    FROM
        CONSINCO.GE_REDEPESSOA P, 
        CONSINCO.MAF_FORNECEDOR F
    WHERE P.SEQPESSOA = F.SEQFORNECEDOR
    AND P.SEQREDE IN 
        (SELECT 
            DISTINCT P.SEQREDE
        FROM CONSINCO.GE_REDEPESSOA P
        WHERE P.SEQPESSOA = {seqpessoa})

    """

    base_fornecedor = read_sql(query, cnxn)

    if base_fornecedor["SEQFORNECEDOR"].shape[0] == 1:
        fornecedores_pedido = tuple([base_fornecedor["SEQFORNECEDOR"].values[0], 0])

    else:
        fornecedores_pedido = tuple(base_fornecedor["SEQFORNECEDOR"])

    return fornecedores_pedido

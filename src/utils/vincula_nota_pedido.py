from pandas import DataFrame

def vincula_nota_pedido(linha, pedido):
    quantidade_saldo_nota = linha["VLRPRODUTO"]
    
    pedido_encontrado = pedido.loc[
        (pedido["SEQPRODUTO"] == linha["SEQPRODUTO"])
        & (
            (pedido["VLRSALDO"]) #ANTES ERA (pedido["QTDSALDOTOTAL"] / pedido["QTDEMBALAGEM"])
            >= (quantidade_saldo_nota * 0.01)
        ),
        ["NROPEDIDOSUPRIM", "DTAEMISSAO", "VLRSALDO", "CODGERALOPER"],
    ]

    #Diferença entre o qtd do pedido e qtd da nota, transformando em absoluto
    pedido_encontrado['dif'] = abs(pedido_encontrado['VLRSALDO'] - quantidade_saldo_nota)

    if (
        pedido_encontrado.loc[
            (pedido_encontrado['dif'] == pedido_encontrado['dif'].min()),#(pedido_encontrado["DTAEMISSAO"] == pedido_encontrado["DTAEMISSAO"].max()) & (pedido_encontrado['dif'] == pedido_encontrado['dif'].min()),
            ["NROPEDIDOSUPRIM"],
        ].shape[0]
        == 0
    ):
        numero_pedido = [1,0]#DataFrame({"NROPEDIDOSUPRIM":[0], "CODGERALOPER":[0]}, index=[0])

    else:
        numero_pedido = pedido_encontrado.loc[
            (pedido_encontrado['dif'] == pedido_encontrado['dif'].min()),#(pedido_encontrado["DTAEMISSAO"] == pedido_encontrado["DTAEMISSAO"].max()) & (pedido_encontrado['dif'] == pedido_encontrado['dif'].min()),
            ["NROPEDIDOSUPRIM", "CODGERALOPER"]
        ]
        if numero_pedido["CODGERALOPER"].nunique() > 1:
            numero_pedido = [0,0]
        else:
            numero_pedido = numero_pedido.values[0]

    return numero_pedido

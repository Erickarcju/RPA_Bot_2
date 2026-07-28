def vincula_qtdembalagem_item(linha, pedido):
    quantidade_minimo_saldo_pedido = linha["VLRPRODUTO"] * 0.01

    pedido_encontrado = pedido.loc[
        (pedido["SEQPRODUTO"] == linha["SEQPRODUTO"])
        & (
            (pedido["VLRSALDO"]) #ANTES ERA (pedido["QTDSALDOTOTAL"] / pedido["QTDEMBALAGEM"])
            >= quantidade_minimo_saldo_pedido
        ),
        ["NROPEDIDOSUPRIM", "DTAEMISSAO", "VLRSALDO", "QTDEMBALAGEM", "EMBALAGEM"],
    ]

    if (
        pedido_encontrado.loc[
            pedido_encontrado["DTAEMISSAO"] == pedido_encontrado["DTAEMISSAO"].max(),
            ["QTDEMBALAGEM"],
        ].shape[0]
        == 0
    ):
        embalagem = 0

    else:
        qte_embalagem = pedido_encontrado.loc[
            (pedido_encontrado["DTAEMISSAO"] == pedido_encontrado["DTAEMISSAO"].max()),
            ["QTDEMBALAGEM"],
        ].values[0][0]
        tip_embalagem = pedido_encontrado.loc[
            (pedido_encontrado["DTAEMISSAO"] == pedido_encontrado["DTAEMISSAO"].max()),
            ["EMBALAGEM"],
        ].values[0][0]

        embalagem = tip_embalagem + "  " + str(qte_embalagem)

    return embalagem

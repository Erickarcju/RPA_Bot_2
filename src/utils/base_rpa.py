import pandas as pd


def transforma_dados_copiados_em_df(dados_copia: str) -> pd.DataFrame:
    try:
        split_dados_copia = dados_copia.split("\n")

        informacoes_extraidas = []

        for dados in split_dados_copia:
            informacao = dados.replace('\r','').split("\t")
            informacoes_extraidas.append(informacao)

        relacao_de_notas_entrada = pd.DataFrame(
            informacoes_extraidas,
            columns=[
                "Nro. NF",
                "Série",
                "Código Fornec.",
                "Fornecedor",
                "Nat. Operação",
                "Data de Emissão",
                "CGO*",
                "Ref. Pedido*",
                "Valor Total",
                "Chave Acesso*",
                # "NF Orçamento",
                "Manifesto",
                "Receb."
            ],
        )

        # relacao_de_notas_entrada[relacao_de_notas_entrada[4].str.find('Venda')]

        return relacao_de_notas_entrada
    except:
        relacao_de_notas_entrada = pd.DataFrame(
            {
                "Nro. NF" : "",
                "Série" : "",
                "Código Fornec." : "",
                "Fornecedor" : "",
                "Nat. Operação" : "",
                "Data de Emissão" : "",
                "CGO*" : "",
                "Ref. Pedido*" : "",
                "Valor Total" : "",
                "Chave Acesso*" : "",
                # "NF Orçamento",
                "Manifesto" : "",
                "Receb." : ""
            },
            index= [0]
        )

        return relacao_de_notas_entrada


def extrai_somente_numero(caracter: str) -> int:
    ex_numero = []

    for _ in str(caracter):
        try:
            numero = int(_)
            ex_numero.append(numero)

        except ValueError:
            continue

    numero_pedido = "".join(str(numero) for numero in ex_numero)

    try:
        return int(numero_pedido)
    except:
        return 0

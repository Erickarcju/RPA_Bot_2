import pyautogui
import sys
from pyperclip import paste
from time import sleep, time
import pandas as pd
from pywinauto.keyboard import send_keys
from datetime import datetime, timedelta
import traceback
from dotenv import load_dotenv
from os import getenv, getlogin
import subprocess
import psutil
import re
from collections import deque

# Database
from src.database.consulta_nota_xml import consulta_nota_xml
from src.database.consulta_pedido import consulta_pedido
from src.database.cgos_entrada import cgos_entrada
from src.database.posicao_pesquisa_cgo import posicao_pesquisa_cgo
from src.database.embalagem import get_embalagens
from src.database.consulta_nro_pedido import consulta_nro_pedido
from src.database.cgo_deposito_fechado import cgos_deposito_fechado
from src.database.nota_deposito_fechado import nota_deposito_fechado

# Utils
from src.utils.open_c5 import open_c5
from src.utils.times import load_times
from src.utils.empresas import get_nro_empresas
from src.utils.load_images import load_images
from src.utils.clicks import click_on_center, click_by_position
from src.utils.base_rpa import transforma_dados_copiados_em_df, extrai_somente_numero
from src.utils.export import to_excel_export
from src.utils.vincula_nota_pedido import vincula_nota_pedido
from src.utils.vincula_qtdembalagem_item import vincula_qtdembalagem_item
from src.utils.cgo_planilha import cgo_planilha
from src.utils.clicks_slice_bar import click_down_vertical, click_up_vertical, click_right_horizontal, click_left_horizontal

# Services
import src.services.telegram as telegram

pyautogui.useImageNotFoundException(False)
load_dotenv()

# CONSTANTS
times = load_times()
nroempresas = get_nro_empresas()
images = load_images()

# PARÂMETROS
fornecedor = getenv("FORNECEDOR")
nota_inicio = getenv("NOTA_INICIO")
nota_fim = getenv("NOTA_FIM")
variacao_de_dias = int(getenv("VARIACAO_DIAS"))

# Variação de Dias
mes_passado = datetime.now() - timedelta(variacao_de_dias)

# Nome do arquivo atual
program_path = 'main.py'

print("Executando")
open_c5()
sleep(times["fast"])

def registrar_log(empresa, nota_fiscal, status, motivo):
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linha = f"{timestamp} - [Empresa {empresa}] [Nota {nota_fiscal}] - Status: {status} | Motivo: {motivo}\n"
    with open("status_bot.txt", "a", encoding="utf-8") as f:
        f.write(linha)

def normalizar_quantidade(texto):
    
    if pd.isna(texto) or str(texto).strip() == '': 
        return "0"
    match = re.search(r'(\d+)', str(texto))
    return match.group(1) if match else "0"

def close_powershell():
    # Itera sobre todos os processos ativos
    for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'exe']):
        try:
            # Verifica se o processo é um script Python
            if (proc.info['name'] == 'python.exe' or proc.info['name'] == 'python') and getlogin() in proc.info.get('exe'):
                # Verifica se o script em execução é o script desejado
                if program_path in proc.info['cmdline']:
                    # Encerra o processo
                    proc.terminate()
                    print(f"Processo {program_path} encerrado.")
        except:
            pass


fila_empresas = deque(nroempresas)
var_lista_empresa_for = list(fila_empresas)

try:
    while fila_empresas:
        nroempresa = fila_empresas.popleft()
        start_time = time()
        telegram.sendMessage(
            f"⏱ Empresa: {nroempresa} - Início do Processamento da Empresa"
        )

        fila_empresas.append(nroempresa)
        var_lista_empresa_for = list(fila_empresas)

        # Opção Atacado Varejo
        click_on_center(images["menu_atacado_varejo"])

        # Opção Botão Recebimento NF-e
        click_on_center(images["menu_recebimento_nfe"])

        # Seleciona Empresa
        send_keys(str(nroempresa))
        sleep(times["very_fast"])

        # Escolhe o Fornecedor
        if len(fornecedor) > 0 or not (fornecedor == None):
            [send_keys("{TAB}", pause=1) for rep in range(0, 2)]
            send_keys(str(fornecedor))
            sleep(times["very_fast"])         

        # TAB para Preencher a Data Inicio
        [send_keys("{TAB}", pause=1) for rep in range(0, 1)]
        sleep(times["very_fast"])
        send_keys(mes_passado.strftime("%d/%m/%Y"))
        send_keys("{TAB}")
        sleep(times["fast"])

        # Verifica se há mensagem de aviso 30 +
        send_keys("{ENTER}")
        sleep(times["fast"])

        if len(nota_inicio) > 0 or not (nota_inicio == None):
            send_keys("{TAB}")
            send_keys(str(nota_inicio))

        if len(nota_fim) or not (nota_fim == None):
            send_keys("{TAB}")
            send_keys(str(nota_fim))

        # Visualizar Notas com Manifesto
        # click_on_center(images["manifesto"])

        # Visualizar somente notas de compras / bonificação
        click_on_center(images["notas_compras"])

        # BUSCAR NFe
        send_keys("{F8}")
        sleep(times["ultra_slow"])

        # Arrasta para baixo a Barra de Rolagem
        # click_down_vertical()

        # Localiza Botão CGO
        loc_btn_cgo_nf = pyautogui.locateCenterOnScreen(
            images["cgo_nfe"], confidence=0.85
        )

        # Reduz coluna chaveNF para Receb aparecer
        click_left_horizontal()

        # Clica na Primeira Nota Selecionar CGO
        if loc_btn_cgo_nf:
            click_by_position(loc_btn_cgo_nf[0], loc_btn_cgo_nf[1] + 30)
            
        else:
            registrar_log(nroempresa, "Geral", "INTERROMPIDO", "Botão CGO não localizado na tela principal.")
            close_powershell()
            # subprocess.Popen(['python', 'main.py'])
            # sys.exit()
            
        # Seleciona Todas as Linhas para Liberar
        send_keys("{VK_SHIFT down}" "{VK_END down}")
        sleep(times["very_slow"])

        send_keys("^c")
        sleep(times["very_slow"])
        notas_texto = paste()
        sleep(times["very_slow"])

        send_keys("{VK_SHIFT up}" "{VK_END up}")
        sleep(times["fast"])

        # Retirando Selecao
        send_keys("{HOME}")
        sleep(times["medium"])
        send_keys("{DOWN}") 
        sleep(times["very_fast"])
        send_keys("{UP}")
        sleep(times["very_fast"])

        lista_exportacao = []
        try:
            informacao_notas = transforma_dados_copiados_em_df(notas_texto)
            informacao_notas['Código Fornec.'] = pd.to_numeric(informacao_notas['Código Fornec.'], errors='coerce')
            qtd_envio_telegram = informacao_notas[informacao_notas['Código Fornec.'] >= 1000].shape[0]
            nfs_intercompany = informacao_notas[informacao_notas['Código Fornec.'] < 1000].shape[0]

        except:
            print(f"Não há notas a serem processadas na empresa {nroempresa}")

            click_right_horizontal()
            sleep(times["fast"])

            fechar_btn = pyautogui.locateCenterOnScreen(
                images["fechar"], confidence=0.85
            )

            if fechar_btn != None:
                click_by_position(fechar_btn[0], fechar_btn[1])
        
            telegram.sendMessage(
                f"✔️ Empresa: {nroempresa} - Não há notas a serem processadas!"
            )

            continue

        qtd_repeticao_valid_notas = informacao_notas.shape[0]
        nfs_entrada = 0
        
        try:
            # Controla a execução de notas (mude para range(0, 1) para testar apenas a primeira nota)
            for rep in range(0, qtd_repeticao_valid_notas):
                chave_nota = informacao_notas.loc[rep, "Chave Acesso*"]
                cgo_ja_relacionado = informacao_notas.loc[rep, "CGO*"]
                natureza_operacao = informacao_notas.loc[rep, "Nat. Operação"]
                # nro_fornecedor = int(informacao_notas.loc[rep, "Código Fornec."]) if informacao_notas.loc[rep, "Código Fornec."] != '' else 0
                valor = informacao_notas.loc[rep, "Código Fornec."]
                nro_fornecedor = int(valor) if not pd.isna(valor) else 0
                nroempresa = int(nroempresa)

                # Nota
                nota = informacao_notas.iloc[rep : (rep + 1), :]

                # Localiza Botão (Cinza) Nota Selecionada
                loc_btn_nota_selecao = pyautogui.locateCenterOnScreen(
                    images["nota_selecao_gray"]
                )

                # Localiza Botão (VERDE E YELLOW)
                if loc_btn_nota_selecao == None:
                    loc_btn_nota_selecao = pyautogui.locateCenterOnScreen(
                        images["nota_selecao_green"]
                    )
                elif loc_btn_nota_selecao == None:
                    loc_btn_nota_selecao = pyautogui.locateCenterOnScreen(
                        images["nota_selecao_yellow"]
                    )

                # Valida CGOs
                if (
                    loc_btn_nota_selecao == None
                    or nro_fornecedor < 300
                    or
                    (
                        not ("VENDA" in natureza_operacao.upper())
                        and not ("VND" in natureza_operacao.upper())
                        and not ("VDA" in natureza_operacao.upper())
                        and not ("VD" in natureza_operacao.upper())
                    )
                ):
                    registrar_log(nroempresa, chave_nota, "PULADA", f"Filtro de CGO/Natureza não atendido. Fornecedor: {nro_fornecedor}")
                    send_keys("{DOWN}")
                    sleep(times["fast"])

                    continue

                else:

                    # Clica no Botão CGO da Próxima Nota
                    click_by_position(
                        loc_btn_cgo_nf[0], loc_btn_nota_selecao[1], clicks=2
                    )

                    # CGO Fiscal Mercadoria
                    pedido_relacionado = informacao_notas.loc[
                            rep, "Ref. Pedido*"
                            ].split("/")

                    pedidos = []
                    if (
                        len(pedido_relacionado) >= 1 and pedido_relacionado[0] != ""
                    ):  
                        for nropedido in pedido_relacionado:
                            if extrai_somente_numero(nropedido) == 0:
                                continue

                            pedido_atual = consulta_nro_pedido(
                                chave_nota,
                                nroempresa,
                                extrai_somente_numero(nropedido),
                            )
                            if not pedido_atual.empty:
                                pedidos.append(pedido_atual)

                    try:
                        pedido = pd.concat(pedidos)
                    except:

                        try:
                            pedido = consulta_pedido(
                                chave_nota_consulta=chave_nota, nroempresa=nroempresa
                            )
                        except:
                            pass
                    
                    try:
                        nota_xml = consulta_nota_xml(chave_nota)

                        nota_xml[["nropedido", 'cgo']] = nota_xml.apply(
                            lambda linha: vincula_nota_pedido(linha, pedido), axis=1, result_type= 'expand'
                        ).fillna(0).astype(int)
                        
                        nota_xml["embalgem_pedido"] = nota_xml.apply(
                            lambda linha: vincula_qtdembalagem_item(linha, pedido),
                            axis=1,
                        )
                        
                    except Exception as e:
                        registrar_log(nroempresa, chave_nota, "ERRO", f"Falha de mapeamento de pedidos no XML SQL: {e}")
                        # Fecha pág CGO
                        send_keys("{ESC}")
                        sleep(times["fast"])

                        # Seleciona a Proxima Nota
                        send_keys("{DOWN}")
                        sleep(times["fast"])
                        continue

                    try:
                            
                        #Contagem_CGO
                        qtd_cgo = nota_xml['cgo'].value_counts()
                        #Escolha do CGO com mais pedido relacionado
                        cgo_escolhido = qtd_cgo[qtd_cgo == qtd_cgo.max()].index[0]

                        #A nota é depósito fechado  
                        is_deposito_fechado = nota_deposito_fechado(chave_nota_consulta=chave_nota) 
                        #cgo deposito fechado
                        cgo_deposito_fechado = cgos_deposito_fechado()

                        if is_deposito_fechado and cgo_escolhido not in (cgo_deposito_fechado):
                            cgo_escolhido = 0           

                        # Neutralizando o os pedidos que não possuem o mesmo cgo
                        nota_xml.loc[nota_xml['cgo'] != cgo_escolhido, 'nropedido'] = 0     
                    
                    except:
                        cgo_escolhido = 0

                    if cgo_escolhido == 0:
                        registrar_log(nroempresa, chave_nota, "NÃO FINALIZADA", "CGO inválido (0) ou inconsistente com parâmetros de Depósito Fechado.")
                        # Fecha pág CGO
                        send_keys("{ESC}")
                        sleep(times["fast"])

                        # Seleciona a Proxima Nota
                        send_keys("{DOWN}")
                        sleep(times["fast"])

                        # Dados da Nota Fiscal Vazio, pois não relacionou CGO
                        nota_xml_dados = [
                            {
                                "SEQPRODUTO": "",
                                "CFOP": "",
                                "QTDEMBALAGEM": "",
                                "QUANTIDADE": "",
                                "VLRPRODUTO": "",
                                "DADOSXML": "",
                                "UNIDADEXML": "",
                                "QUANTIDADEMBXML": "",
                                "tipo_qtde_xml": "",
                                "qtde_solicitada": "",
                                "embalagem_relacionada": "",
                                "CGO": str(cgo_escolhido),
                                "nropedido": "",
                                "embalgem_pedido": "",
                                "embalagem_selecionada": "",
                            }
                        ]

                        # Transforma em DF
                        #nota_xml = pd.DataFrame(nota_xml_dados)

                        # Relaciona as informações da nota fiscal com o detalhe a nível de item
                        linha_exportacao = nota.merge(pd.DataFrame(nota_xml_dados), how="cross")

                        # Insere a informação na lista declarada anteriormente
                        lista_exportacao.append(linha_exportacao)

                        continue
                    
                    
                    else:

                        nota_xml["CGO"] = cgo_escolhido
                        
                        # Seleciona CGO
                        try:
                            qtde_rep = posicao_pesquisa_cgo(cgo_escolhido) + 1

                            [
                                send_keys("{DOWN}", pause=0.75)
                                for rep in range(1, qtde_rep)
                                
                            ]

                            send_keys("{ENTER}")
                            sleep(times["fast"])

                            #Verifica se há infomativo sobre mudança de CGO
                            loc_btn_subs_cgo = pyautogui.locateCenterOnScreen(
                                    images["com_cgo_selecionado"]
                                )
                            if loc_btn_subs_cgo != None:
                                
                                send_keys("{ENTER}")        
                                sleep(times["fast"])
                                

                        except Exception as e:
                            registrar_log(nroempresa, chave_nota, "ERRO", f"Erro mecânico ao navegar na lista física de CGOs: {e}")
                            # Fecha pág CGO
                            send_keys("{ESC}")
                            sleep(times["fast"])

                            # Seleciona a Proxima Nota
                            send_keys("{DOWN}")
                            sleep(times["fast"])
                            continue

                        # Ordena DataFrame por seqproduto
                        nota_xml.sort_values("SEQNFITEM", inplace=True)
                        
                        nota_xml.reset_index(drop=True, inplace=True)

                        # Relaciona as informações da nota fiscal com o detalhe a nível de item
                        linha_exportacao = nota.merge(nota_xml, how="cross")

                        valor_selecao_pedido = nota_xml["nropedido"].astype(int).unique()

                        # Localiza Botão Ref Pedido
                        loc_btn_ref_pedido = pyautogui.locateCenterOnScreen(
                            images["ref_pedido"], confidence=0.85
                        )

                        if not(0 in valor_selecao_pedido):
                            # Clica na Primeira Nota Relacionar Pedido
                            click_by_position(
                                loc_btn_ref_pedido[0], loc_btn_nota_selecao[1], clicks=2
                            )
                            sleep(times["fast"])
                            loc_btn_filtro = pyautogui.locateCenterOnScreen(
                                images["filtro_pedido"], confidence=0.85
                            )

                            # Digita Numero Pedido
                            for n_pedido in valor_selecao_pedido:
                                if n_pedido == 0:
                                    continue

                                else:
                                    # Clica no Botão para Filtrar Pedido
                                    print(loc_btn_filtro)
                                    telegram.sendDevMessage(loc_btn_filtro)

                                    if loc_btn_filtro is not None:
                                        click_by_position(
                                            loc_btn_filtro[0],
                                            loc_btn_filtro[1],
                                        )
                                        send_keys("^a")
                                        sleep(times["fast"])
                                    else:
                                        registrar_log(nroempresa, chave_nota, "NÃO FINALIZADA", f"Botão filtro_pedido não foi achado na tela para o pedido {n_pedido}")
                                        send_keys("{ESC}")
                                        sleep(times["fast"])
                                        continue

                                    # Digita o Pedido
                                    send_keys(str(extrai_somente_numero(n_pedido)))
                                    sleep(times["very_fast"])

                                    # Clica no Botão para Pesquisar Itens
                                    send_keys("{F8}")  # Atalho Pesquisar Produtos
                                    sleep(times["super_slow"])

                                    # Localiza Botão DATA PEDIDO, ITEM, ITEM_PRODUTO
                                    loc_btn_data_pedido = (
                                        pyautogui.locateCenterOnScreen(
                                            images["data_pedido"], confidence=0.75
                                        )
                                    )
                                    loc_btn_item = pyautogui.locateCenterOnScreen(
                                        images["item"], confidence=0.85
                                    )

                                    # Clica no Botão Data Pedido para Selecionar o Primeiro Item do Pedido de Compra
                                    if loc_btn_data_pedido:
                                        print('Data Pedido encontrada!')
                                        click_by_position(
                                            loc_btn_data_pedido[0],
                                            loc_btn_data_pedido[1] + 30,
                                        )

                                    else:
                                        registrar_log(nroempresa, chave_nota, "NÃO FINALIZADA", "Coluna data_pedido do vínculo sumiu ou não carregou.")
                                        try:
                                            telegram.sendDevMessage(f'Não foi possível reconhecer a imagem na {nroempresa}')
                                        except Exception as e:
                                            print(f'Erro ao mandar mensagem no telegram {e}')
                                        send_keys("{ESC}")
                                        sleep(times["fast"])
                                        continue

                                    # Seleciona Todas as Linhas para Liberar
                                    send_keys("{VK_SHIFT down}" "{VK_END down}")
                                    sleep(times["fast"])

                                    send_keys("{VK_SHIFT up}" "{VK_END up}")
                                    sleep(times["fast"])

                                    # Clica no Botão Item para Selecionar o Primeiro Item da Nota Fiscal
                                    if loc_btn_item is not None:
                                        click_by_position(
                                            loc_btn_item[0], loc_btn_item[1] + 30
                                        )
                                    
                                    else:
                                        print("Item não encontrado")
                                        send_keys("{ESC}")
                                        sleep(times["fast"])
                                        continue

                                    # Seleciona Todas as Linhas para Liberar
                                    send_keys("{VK_SHIFT down}" "{VK_END down}")
                                    sleep(times["fast"])

                                    send_keys("{VK_SHIFT up}" "{VK_END up}")
                                    sleep(times["fast"])

                                    # Clica no Botão para Associar Pedido com Nota Fiscal
                                    click_on_center(images["associa_pedido"])
                                    sleep(times["super_slow"])

                                    # Advertencia imagem
                                    loc_info_adv = pyautogui.locateCenterOnScreen(
                                            images["advertencia_recebimento_deposito_fechado"], confidence=0.85
                                        )

                                    # Verifica se tem advertencia deposito fechado
                                    while loc_info_adv != None:
                                        loc_info_adv = pyautogui.locateCenterOnScreen(
                                            images["advertencia_recebimento_deposito_fechado"], confidence=0.85
                                        )
                                        # Seleciona OK Atualizado com Sucesso
                                        send_keys("{ENTER}")
                                        sleep(times["Normal"])

                                    # Clica no Botão para Atualizar Vinculo
                                    send_keys("{F4}")  # Atalho Atualizar

                                    while True:
                                        loc_info_att = pyautogui.locateCenterOnScreen(
                                            images["infos_att"], confidence=0.85
                                        )
                                        loc_nota_alterada = pyautogui.locateCenterOnScreen(
                                            images["nota_alterada"], confidence=0.85
                                        )
                                        if loc_info_att:
                                            # Seleciona OK Atualizado com Sucesso
                                            send_keys("{ENTER}")
                                            sleep(times["fast"])
                                            break
                                        # CORRIGIR NOTA ESTÁ SENDO ALTERADA
                                        elif loc_nota_alterada:
                                            #raise Exception()
                                            send_keys("{ENTER}")
                                            sleep(times["fast"])
                                            # Clica no Botão Encerrar
                                            send_keys("{F10}")  # Atalho Encerrar
                                            sleep(times["slow"])
                                            # Clica no Botão não salvar alterações
                                            send_keys("{LEFT}")  
                                            sleep(times["fast"])
                                            send_keys("{ENTER}")
                                            sleep(times["fast"])
                                            break   

                            loc_btn_item_produto = pyautogui.locateCenterOnScreen(
                                images["item_produto"], confidence=0.8
                            )

                            sleep(times["fast"])
                            send_keys("{HOME}")
                            sleep(times["very_fast"])

                            try:
                                embalagens_historica = get_embalagens(
                                    nro_empresa=int(nroempresa),
                                    chave_nota=chave_nota,
                                    seq_produtos=nota_xml["SEQPRODUTO"]
                                    .unique()
                                    .tolist(),
                                )
                            except:
                                continue

                            # <<< LOOP TRATADO E CORRIGIDO DE COMPARAÇÃO DE EMBALAGENS VIA REGEX >>>
                            for item_nf in nota_xml.index:
                                # Localiza Botão do Item Selecionado
                                loc_btn_item_selecao = pyautogui.locateCenterOnScreen(
                                    images["item_selecionado"]
                                )
                                loc_btn_embalagem = pyautogui.locateCenterOnScreen(
                                    images["embalagem"]
                                )
                                sleep(times["very_fast"])

                                if loc_btn_item_selecao == None:
                                    break

                                else:
                                    # Clica na embalagem do Item
                                    click_by_position(
                                        loc_btn_embalagem[0], loc_btn_item_selecao[1]
                                    )

                                    # Copia embalagem
                                    send_keys("^c")
                                    sleep(times["very_fast"])

                                    # Compara e Valida Tipo embalagem
                                    embalagem_relacianada = paste()
                                    item_codigo = nota_xml.loc[item_nf, "SEQPRODUTO"]
                                    
                                    try:
                                        embalagem_historica = str(
                                            embalagens_historica.loc[
                                                item_nf, "EMBALAGEM"
                                            ]
                                        )
                                    except:
                                        embalagem_historica = "NÃO ENCONTRADA"

                                    last_embalagem_relacionada = None
                                    direction = "{DOWN}"
                                    already_change = False

                                    while True:
                                        # Aplica a normalização numérica via regex nas strings comparadas
                                        val_banco_num = int(normalizar_quantidade(nota_xml.loc[item_nf, "embalagem_relacionada"]))
                                        val_hist_num = int(normalizar_quantidade(embalagem_historica))
                                        val_tela_num = int(normalizar_quantidade(embalagem_relacianada))

                                        if (val_banco_num == val_tela_num or val_hist_num == val_tela_num):
                                            send_keys("{ENTER}")
                                            sleep(times["very_fast"])

                                            # Proxima Nota
                                            send_keys("{DOWN}")
                                            sleep(times["very_fast"])

                                            break

                                        else:
                                            if (
                                                embalagem_relacianada
                                                == last_embalagem_relacionada
                                                and already_change
                                            ):
                                                registrar_log(nroempresa, chave_nota, "DIVERGÊNCIA EMBALAGEM", f"Item {item_codigo}: Valor lido '{embalagem_relacianada}' não bate com o esperado.")
                                                embalagem_relacianada = 'Não Encontrada'

                                                break

                                            elif (
                                                embalagem_relacianada
                                                == last_embalagem_relacionada
                                            ):
                                                direction = "{UP}"
                                                already_change = True

                                            # Proxima embalagem
                                            send_keys(f"{direction}")
                                            sleep(times["very_fast"])

                                            # Copia embalagem
                                            send_keys("^c")
                                            sleep(times["very_fast"])

                                            last_embalagem_relacionada = (
                                                embalagem_relacianada
                                            )
                                            embalagem_relacianada = paste()

                                    # Real Selecionada (Alteração)
                                    linha_exportacao.loc[item_nf, "embalagem_selecionada"] = embalagem_relacianada

                        # Clica no Botão para Atualizar Vinculo
                        send_keys("{F4}")  # Atalho Atualizar
                        while True:
                            loc_info_att = pyautogui.locateCenterOnScreen(
                                images["infos_att"], confidence=0.85
                            )
                            loc_nota_alterada = pyautogui.locateCenterOnScreen(
                                images["nota_alterada"], confidence=0.85
                            )
                            if loc_info_att:
                                # Seleciona OK Atualizado com Sucesso
                                send_keys("{ENTER}")
                                sleep(times["fast"])
                                send_keys("{F10}")  # Atalho Encerrar
                                sleep(times["slow"])
                                break
                            # CORRIGIR NOTA ESTÁ SENDO ALTERADA
                            elif loc_nota_alterada:
                                #raise Exception()
                                send_keys("{ENTER}")
                                sleep(times["fast"])
                                # Clica no Botão Encerrar
                                send_keys("{F10}")  # Atalho Encerrar
                                sleep(times["slow"])
                                # Clica no Botão não salvar alterações
                                send_keys("{LEFT}")  
                                sleep(times["fast"])
                                send_keys("{ENTER}")
                                sleep(times["fast"])
                                break   

                        # Proteção explicativa contra o KeyError da coluna final
                        if "embalagem_selecionada" not in linha_exportacao.columns:
                            linha_exportacao["embalagem_selecionada"] = "Não Encontrada"
                        
                        qt_itens_sem_pedido = linha_exportacao[(linha_exportacao["nropedido"] == 0) | (linha_exportacao["embalagem_selecionada"] == 'Não Encontrada')][
                            "nropedido"
                        ].count()                            

                        if qt_itens_sem_pedido == 0:

                            # Arrasta a barra de rolagem para a direita
                            # click_right_horizontal()

                            # Clica para Selecionar no para Gerar Recebimento
                            loc_btn_ref_gerar_rec = pyautogui.locateCenterOnScreen(
                                images["referencia_gerar_nota"], confidence=0.95
                            )
                            click_by_position(
                                loc_btn_ref_gerar_rec[0], loc_btn_nota_selecao[1]
                            )
                            sleep(times["medium"])
                            # Pressiona Enter
                            send_keys("{ENTER}")

                            # Arrasta a barra de rolagem para a esquerda
                            # click_left_horizontal()

                            # Exportar Recebimento
                            linha_exportacao["Receb."] = 1
                            nfs_entrada += 1
                            registrar_log(nroempresa, chave_nota, "SUCESSO", "Processamento concluído e recebimento gerado.")
                        else:
                            registrar_log(nroempresa, chave_nota, "NÃO FINALIZADA", f"A nota possui {qt_itens_sem_pedido} itens órfãos/sem pedido associado.")

                    # Insere a informação na lista declarada anteriormente
                    lista_exportacao.append(linha_exportacao)

                    # Clica na Primeira Nota Relacionar Pedido
                    click_by_position(
                        loc_btn_ref_pedido[0], loc_btn_nota_selecao[1]
                    )

                    # Seleciona a Proxima Nota
                    send_keys("{DOWN}")
                    sleep(times["normal"])

            # Exportar nova listagem das empresas (Alinhado fora do loop das notas)
            export_list_empresas = pd.DataFrame(var_lista_empresa_for)
            export_list_empresas.to_csv("lista_empresa.csv", index=False)

        except Exception:
            registrar_log(nroempresa, chave_nota if 'chave_nota' in locals() else "Desconhecida", "CRASH", f"Falha de execução no bloco interno de notas.")
            traceback.print_exc()
            telegram.sendDevMessage(f"❌ Aconteceu um erro na empresa {nroempresa}")
            telegram.sendDevMessage(f"❌ Erro: {traceback.format_exc()}")
            # Erro CGO INVÁLIDO
            if (
                pyautogui.locateCenterOnScreen(images["erro_cgo"], confidence=0.85)
                != None
            ):
                send_keys("{ESC}")
                sleep(times["fast"])
            elif (
                pyautogui.locateCenterOnScreen(
                    images["erro_pesquisa_cgo"], confidence=0.85
                )
                != None
                or pyautogui.locateCenterOnScreen(
                    images["erro_pedidos_de_compras_cgo"], confidence=0.85
                )
                != None
            ):
                # Tratamento Erro em Pesquisa
                click_on_center(images["encerrar"])
            elif (
                pyautogui.locateCenterOnScreen(images["nota_alterada"], confidence=0.85)
                != None
            ):
                telegram.sendDevMessage("ERRO: EMPRESAS ESTÃO SENDO ALTERADAS")
                send_keys("{ENTER}")
                sleep(times["fast"])
                send_keys("{F10}")
                fechar_btn = pyautogui.locateCenterOnScreen(
                    images["fechar"], confidence=0.85
                )
                if fechar_btn != None:
                    click_by_position(fechar_btn[0], fechar_btn[1])

                telegram.sendMessage(
                    f"🛑 Empresas começaram a ser processadas - RPA ENCERRADO"
                )
                exit()

        # EXPORT TO EXCEL
        if len(lista_exportacao) > 0:
            to_excel_export(lista_exportacao, nroempresa=nroempresa)
        
        # Arrasta para baixo a Barra de Rolagem
        # click_up_vertical()
        # Gera Recebimento
        click_on_center(images["gera_recebimento"])

        duration = int(time() - start_time)
        duration_string = f'{f"{int(duration // 3600)} hora(s), " if (duration // 3600) > 0 else ""}{f"{int(duration % 3600 // 60)} minuto(s) e " if (duration % 3600 // 60) > 0 else ""}{int(duration % 60)} segundo(s)'
        telegram.sendMessage(
            f"✔️ Empresa: {nroempresa} - Fim do Processamento da Empresa - Qt. NFs Avaliadas: {qtd_envio_telegram} - Qt. NFs com Entrada: {nfs_entrada} - Qt. Intercompany: {nfs_intercompany} - Tempo de Execução: {duration_string}"
        )

        while True:
            notas_inconsistencia = pyautogui.locateCenterOnScreen(
                images["notas_inconsistencia"], confidence=0.85
            )
            notas_sucesso = pyautogui.locateCenterOnScreen(
                images["notas_sucesso"], confidence=0.85
            )
            notas_sem_importacao = pyautogui.locateCenterOnScreen(
                images["notas_sem_importacao"], confidence=0.85
            )
            nota_alterada = pyautogui.locateCenterOnScreen(
                images["nota_alterada"], confidence=0.85
            )
            notas_divergencias = pyautogui.locateCenterOnScreen(
                images["nota_divergencia"], confidence=0.85
            )
            if notas_inconsistencia:
                click_on_center(images["bt_nao"])
                sleep(times["slow"])
            elif notas_divergencias:
                click_on_center(images["btn_nao"])
                sleep(times["slow"])
            elif notas_sucesso or notas_sem_importacao:
                send_keys("{ENTER}")
                sleep(times["slow"])
            elif nota_alterada:
                telegram.sendDevMessage("ERRO: EMPRESA ESTÁ SENDO ALTERADAS")
                send_keys("{ENTER}")
                sleep(times["fast"])
                send_keys("{F10}")
                fechar_btn = pyautogui.locateCenterOnScreen(
                    images["fechar"], confidence=0.85
                )
                if fechar_btn != None:
                    click_by_position(fechar_btn[0], fechar_btn[1])
                break

            if notas_inconsistencia or notas_sucesso or notas_sem_importacao:
                send_keys("{F10}")  # Atalho Encerrar
                sleep(times["normal"])
                break  # Fim da Execução

    print("Finalizado com total sucesso!")
except:
    telegram.sendDevMessage("❌ Aconteceu um erro!")
    telegram.sendDevMessage(f"❌ Erro: {traceback.format_exc()}")
    close_powershell()
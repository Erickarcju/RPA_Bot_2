# # %%
# import subprocess
# import psutil
# from time import sleep
# import pandas as pd
# from os import path, getcwd, getlogin

# # %%
# program_path = 'main.py'

# # %%
# def close_powershell():
#     # Itera sobre todos os processos ativos
#     for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'exe']):
#         try:
#             # Verifica se o processo é um script Python
#             if (proc.info['name'] == 'python.exe' or proc.info['name'] == 'python') and getlogin() in proc.info.get('exe'):
#                 # Verifica se o script em execução é o script desejado
#                 if program_path in proc.info['cmdline']:
#                     # Encerra o processo
#                     proc.terminate()
#                     print(f"Processo {program_path} encerrado.")
#         except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
#             pass

# # %%
# # Fecha execução main.py
# close_powershell()
# sleep(5)
# print("Executando...")
# while True:
#     try:
#         # Transforma todo processo em lista
#         processos = []
#         for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'exe']):
#             name = proc.info['name']
#             cmdline = proc.info['cmdline']
#             path_execution = proc.info.get('exe')
#             processos.append([name, cmdline, path_execution])

#         # Levanta todos os processos em aberto
#         processos_abertos = pd.DataFrame(processos)
#         # print(1)
#         # Conta quantos processos do program path está sendo executado
#         qtd_aberto_exct_program_path = processos_abertos[
#             (processos_abertos[1].astype('str').str.contains(program_path)) &
#             (processos_abertos[0].astype('str').str.contains('python')) &
#             (processos_abertos[2].astype('str').str.contains(getlogin()))
#             ].shape[0]
#         # print(qtd_aberto_exct_program_path)
#         # print(qtd_aberto_exct_program_path)
#         # print(2)
#         if qtd_aberto_exct_program_path == 0:
#             # print(qtd_aberto_exct_program_path)
#             # print(3)
#             # break
#             subprocess.run(['powershell', '-Command', f'Start-Process powershell -ArgumentList "python {program_path}"'])
#             sleep(10)
#         else:
#             pass
#     except:
#         # Fecha execução main.py
#         close_powershell()
#         sleep(5)
#         continue

# %%
import subprocess
import psutil
from time import sleep
import pandas as pd
from os import path, getcwd, getlogin

# %%
program_path = 'main.py'

# %%
def close_powershell():
    print(f"🔄 Procurando instâncias de {program_path} para encerrar...")
    # Itera sobre todos os processos ativos
    for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'exe']):
        try:
            name = proc.info.get('name') or ""
            cmdline = proc.info.get('cmdline') or []
            exe_path = proc.info.get('exe') or ""
            
            # Verifica se o processo é um script Python do usuário atual
            if ('python' in name.lower()) and getlogin().lower() in exe_path.lower():
                # Verifica se o script em execução é o script desejado
                if any(program_path in str(arg) for arg in cmdline):
                    proc.terminate()
                    print(f"💥 Processo antigo {program_path} encerrado.")
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
        except Exception as e:
            print(f"⚠️ Erro ao tentar encerrar processo: {e}")

# %%
# Fecha execução inicial para garantir ambiente limpo
close_powershell()
sleep(5)
print("🚀 Monitor Realtime Ativo. Monitorando execução do robô...")

while True:
    try:
        processos = []
        for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'exe']):
            try:
                name = proc.info.get('name') or ""
                cmdline = proc.info.get('cmdline') or []
                path_execution = proc.info.get('exe') or ""
                processos.append([name, cmdline, path_execution])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        # Transforma os processos em DataFrame para análise rápida
        processos_abertos = pd.DataFrame(processos, columns=['name', 'cmdline', 'exe'])
        
        # Tratativa de segurança para evitar que colunas None quebrem o filtro de string
        processos_abertos['name'] = processos_abertos['name'].astype(str)
        processos_abertos['cmdline'] = processos_abertos['cmdline'].astype(str)
        processos_abertos['exe'] = processos_abertos['exe'].astype(str)

        # Conta quantos processos do program path estão ativos de verdade
        usuario_atual = getlogin().lower()

        filtro = (
            processos_abertos['cmdline'].str.lower().str.contains('main.py', na=False)&
            processos_abertos['name'].str.lower().str.contains('python', na=False)
        )
        # filtro = (
        #     processos_abertos['cmdline'].str.contains(program_path, na=False) &
        #     processos_abertos['name'].str.contains('python', na=False) &
        #     processos_abertos['exe'].str.lower().str.contains(usuario_atual, na=False)
        # )
        
        qtd_aberto_exct_program_path = processos_abertos[filtro].shape[0]

        #para verificar os processor que estamos monitorando 
        # print("\n===== PROCESSOS PYTHON ENCONTRADOS =====")

        # for linha in processos_abertos[
        #     processos_abertos['name'].str.contains('python', case=False, na=False)
        # ].itertuples():
        #     print("NOME:", linha.name)
        #     print("CMD:", linha.cmdline)
        #     print("EXE:", linha.exe)
        #     print("-----------------------")

        if qtd_aberto_exct_program_path == 0:
            print(f"🚨 {program_path} não está rodando! Disparando nova janela...")
            
            caminho_completo = path.join(getcwd(), program_path)
            
            # TRATATIVA CRÍTICA: -NoExit faz o PowerShell travar aberto se o robô der erro catastrófico
            comando_cmd = f'cmd.exe /c start "Robo_Fiscal_Main" powershell -NoExit -ExecutionPolicy Bypass -Command "py -3.11 \'{caminho_completo}\'"'

            subprocess.Popen(comando_cmd, shell=True)
            sleep(10)
        else:
            # Robô está rodando perfeitamente, aguarda o próximo ciclo de checagem
            sleep(3)
            
    except KeyboardInterrupt:
        print("🛑 Monitoramento encerrado pelo usuário.")
        break
    except Exception as e:
        print(f"❌ Erro interno no monitor de processos: {e}")
        # Se o monitor falhar por instabilidade, fecha para evitar loops e tenta reestruturar
        close_powershell()
        sleep(5)
        continue
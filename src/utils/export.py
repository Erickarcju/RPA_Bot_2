from os import path, getenv
from pandas import concat
from datetime import datetime
from dotenv import load_dotenv

# Services
import src.services.telegram as telegram


load_dotenv()

path_save = getenv("PATH_SAVE")
path_save_backup = getenv("PATH_SAVE_BACKUP")


def to_excel_export(list_export, nroempresa):
    hoje = datetime.now()
    
    try:
        
        tabela_exportacao_log = concat(list_export)
        # tabela_exportacao_log.to_excel(
        #     path.join(
        #         path_save_backup,
        #         f'{str(int(hoje.timestamp()))}_log_alteracao_{nroempresa}_{hoje.strftime("%d_%m_%Y")}.xlsx',
        #     ),
        #     index=False,
        #     # encoding="utf-8",
        #     engine= 'openpyxl'
        # )
        tabela_exportacao_log.to_excel(
            path.join(
                path_save,
                f'{str(int(hoje.timestamp()))}_log_alteracao_{nroempresa}_{hoje.strftime("%d_%m_%Y")}.xlsx',
            ),
            index=False,
            # encoding="utf-8",
            engine= 'openpyxl'
        )
        
    except:
        
        if not int(getenv("DEV")):
            telegram.sendMessage(
                f"⏰ **Empresa: {nroempresa}** - Não foi possível exportar para XLSX."
            )

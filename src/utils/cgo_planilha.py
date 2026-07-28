# %%
import pandas as pd

# %%
def cgo_planilha(nrofornecedor : int): 
    
    df_cgo_fornecedor = pd.read_excel(r"src/utils/Fornecedores_CGO.xlsx", engine='openpyxl')
    cgo = df_cgo_fornecedor[df_cgo_fornecedor['Código Fornecedor'] == nrofornecedor]['CGO'].values[0]

    return cgo

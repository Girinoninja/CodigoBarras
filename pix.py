import pandas as pd

def processar_arquivo_txt(arquivo_entrada, arquivo_saida_csv, arquivo_saida_txt):
    """
    Processa um arquivo de texto:
    - Salva dados válidos em CSV (chave != '0000')
    - Salva linhas com chave '0000' em TXT (extratos)
    """
    try:
        # Lê o arquivo de texto
        df = pd.read_csv(arquivo_entrada, header=None, names=['linha_completa'])
        
        # Extrai a chave de controle (posição 50 a 54)
        df['chave'] = df['linha_completa'].str[49:50].str.strip()
        
        # Separa os dados
        df_validos = df[df['chave'] == '1'].copy()
        df_extratos = df[df['chave'] != '1'].copy()
        
        # Processa dados válidos
        df_validos['agencia'] = df_validos['linha_completa'].str[1:7].str.strip()
        df_validos['vencimento'] = pd.to_datetime(df_validos['linha_completa'].str[21:29], format='%Y%m%d', errors='coerce').dt.strftime('%Y-%m-%d')
        df_validos['credito'] = pd.to_datetime(df_validos['linha_completa'].str[29:37], format='%Y%m%d', errors='coerce').dt.strftime('%Y-%m-%d')
        df_validos['valor'] = df_validos['linha_completa'].str[87:93].str.strip()
        df_validos['referencia'] = df_validos['linha_completa'].str[58:62].str.strip()
        df_validos['matricula'] = df_validos['linha_completa'].str[50:58].str.strip()
        
        # Salva os arquivos
        df_validos[['agencia', 'vencimento', 'credito', 'valor', 'referencia', 'matricula']].to_csv(arquivo_saida_csv, index=False)
        df_extratos['linha_completa'].to_csv(arquivo_saida_txt, index=False, header=False)
        
        print(f"✅ CSV gerado: '{arquivo_saida_csv}'")
        print(f"📄 TXT de extratos gerado: '{arquivo_saida_txt}'")
        
    except FileNotFoundError:
        print(f"❌ Arquivo '{arquivo_entrada}' não encontrado.")
    except Exception as e:
        print(f"❌ Erro: {e}")

# Como usar
processar_arquivo_txt('dados_pix.txt', 'processados.csv', 'extratos.txt')
import pandas as pd

def processar_arquivo_txt(arquivo_entrada, arquivo_saida):
    """
    Lê um arquivo de texto, extrai trechos de cada linha e salva em um CSV.

    Args:
        arquivo_entrada (str): O caminho para o arquivo de texto de entrada.
        arquivo_saida (str): O caminho para o arquivo CSV de saída.
    """
    try:
        # Lê o arquivo de texto em uma única coluna
        df = pd.read_csv(arquivo_entrada, header=None, names=['linha_completa'])

        # Cria novas colunas aplicando a lógica de slicing
        df['agencia'] = df['linha_completa'].str[1:7].str.strip()
        #df['Conta'] = df['linha_completa'].str[5:15].str.strip()
        #df['DV'] = df['linha_completa'].str[15:16].str.strip()
        df['vencimento'] = (df['linha_completa'].str[21:29].str.strip())
        df['credito'] = df['linha_completa'].str[29:37].str.strip()
        df['valor'] = df['linha_completa'].str[87:93].str.strip()
        df['referencia'] = df['linha_completa'].str[58:62].str.strip()
        df['matricula'] = df['linha_completa'].str[51:58].str.strip()

        df['vencimento'] = pd.to_datetime(df['vencimento'], format='%Y%m%d').dt.strftime('%Y-%m-%d')
        df['credito'] = pd.to_datetime(df['credito'], format='%Y%m%d').dt.strftime('%Y-%m-%d')

        
        # Salva o novo DataFrame no arquivo CSV, sem a coluna original e sem o índice
        df[['agencia', 'vencimento', 'credito', 'valor', 'referencia', 'matricula']].to_csv(arquivo_saida, index=False)

        print(f"✅ Dados processados e salvos com sucesso em '{arquivo_saida}'")
    except FileNotFoundError:
        print(f"❌ Erro: O arquivo '{arquivo_entrada}' não foi encontrado.")
        print("Certifique-se de que o arquivo de texto está na mesma pasta do script.")
    except Exception as e:
        print(f"❌ Ocorreu um erro: {e}")

# --- Configurações para o seu teste ---
# Crie um arquivo de texto chamado 'dados.txt' com linhas de dados
# e coloque-o na mesma pasta deste script.

# Exemplo de conteúdo para o seu arquivo 'dados.txt':
"""
G3533006000000030    2023080720230810826200000005132098601004333179000072023500030000000051320000294000003543533    4                       1        *
F13231413            2629000000000205992016100900000000000260530F00010161912016090001554908                                                     0
G3533003000000770    2013072620130730826700000003893098600000000001043082213053000000000038930000110000000343533    4                       1
"""

# Chame a função para iniciar o processamento
processar_arquivo_txt('dados_pix.txt', 'dados_processados_pix.csv')
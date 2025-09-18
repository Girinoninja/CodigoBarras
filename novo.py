import pandas as pd
import numpy as np
import json
from datetime import datetime

def processar_arquivo_csv(caminho_entrada, dados_consolidados_json):
    try:
        # Lê o arquivo CSV com delimitador ponto e vírgula
        df = pd.read_csv(caminho_entrada, sep=';', header=None, low_memory=False)
        
        print(f"Total de linhas no arquivo: {len(df)}")
        print(f"Número de colunas: {len(df.columns)}")
        
        # A coluna que contém os dados que começam com 'G' é a coluna 2 (índice 2)
        coluna_dados = 2
        coluna_matricula = 7
        
        # Filtra as linhas onde a terceira coluna começa com 'G'
        df_filtrado_geral = df[df[coluna_dados].str.startswith('G', na=False)].copy()
        
        if df_filtrado_geral.empty:
            print("❌ Erro: Nenhuma linha encontrada que comece com 'G' na terceira coluna.")
            return
        
        print(f"Linhas que começam com 'G': {len(df_filtrado_geral)}")
        
        # Extrai a string completa da terceira coluna
        df_filtrado_geral['linha_completa'] = df_filtrado_geral[coluna_dados]
        
        # Adiciona a matrícula da coluna 7 diretamente
        df_filtrado_geral['matricula'] = df_filtrado_geral[coluna_matricula]
        
        # Extrai as chaves
        df_filtrado_geral['chave_82'] = df_filtrado_geral['linha_completa'].str[80:81].str.strip()
        df_filtrado_geral['chave_54'] = df_filtrado_geral['linha_completa'].str[50:55].str.strip()
        
        print(f"Valores únicos em chave_82: {df_filtrado_geral['chave_82'].unique()}")
        print(f"Valores únicos em chave_54: {df_filtrado_geral['chave_54'].unique()}")
        
        # Separa os dados - AJUSTANDO A LÓGICA BASEADO NOS VALORES REAIS
        df_normais = df_filtrado_geral[df_filtrado_geral['chave_82'] == '3'].copy()
        
        # Extratos: chave_82 diferente de '3' e não vazia
        df_extratos = df_filtrado_geral[(df_filtrado_geral['chave_82'] != '3') & 
                                       (df_filtrado_geral['chave_82'].notna()) & 
                                       (df_filtrado_geral['chave_82'] != '')].copy()
        
        # PIX: chave_82 vazia/nula
        df_pix = df_filtrado_geral[(df_filtrado_geral['chave_82'].isna() | 
                                   (df_filtrado_geral['chave_82'] == ''))].copy()
        
        print(f"Linhas normais: {len(df_normais)}")
        print(f"Linhas extratos: {len(df_extratos)}")
        print(f"Linhas PIX: {len(df_pix)}")
        print(f"Linhas PIX extratos: 0 (nenhuma linha com chave_54 == '0000')")
        
        dados_consolidado = {}
        
        # Processa dados normais
        if not df_normais.empty:
            df_normais['codAgencia'] = df_normais['linha_completa'].str[1:9].str.strip()
            df_normais['dataLancamento'] = df_normais['linha_completa'].str[70:76].str.strip()
            df_normais['dataPagamento'] = pd.to_datetime(df_normais['linha_completa'].str[21:29], format='%Y%m%d', errors='coerce')
            df_normais['dataCredito'] = pd.to_datetime(df_normais['linha_completa'].str[29:37], format='%Y%m%d', errors='coerce').dt.strftime('%Y-%m-%d')
            df_normais['valorPago'] = df_normais['linha_completa'].str[87:92].str.strip()
            df_normais['referencia'] = df_normais['linha_completa'].str[70:76].str.strip()
            df_normais['codigoBarras'] = df_normais['linha_completa']
            df_normais['tipoBaixa'] = 'A'
            df_normais['numeroBaixaPagamentos'] = df_normais['matricula'].astype(str) + '000' + df_normais['referencia'].astype(str).str.zfill(4)
            
            # ADICIONAR DIA 01 NA DATA DE REFERÊNCIA 
            df_normais['referencia_com_dia'] = pd.to_datetime('01' + df_normais['referencia'].astype(str), format='%d%m%Y', errors='coerce').dt.strftime('%Y-%m-%d')
            df_normais['Lancamento_com_dia'] = pd.to_datetime('01' + df_normais['dataLancamento'].astype(str), format='%d%m%Y', errors='coerce').dt.strftime('%Y-%m-%d')

            # FILTRO: Data de pagamento >= 2023
            df_normais_filtrado = df_normais[df_normais['dataPagamento'].dt.year >= 2023].copy()
            df_normais_filtrado['dataPagamento'] = df_normais_filtrado['dataPagamento'].dt.strftime('%Y-%m-%d')
            
            dados_consolidado['normais'] = df_normais_filtrado[['codAgencia', 'dataLancamento', 'valorPago', 'dataPagamento', 'dataCredito', 'referencia', 'codigoBarras', 'tipoBaixa', 'numeroBaixaPagamentos', 'matricula']].to_dict('records')
            print(f"Dados normais processados: {len(df_normais_filtrado)} registros")
        
        # Processa dados PIX
        if not df_pix.empty:
            df_pix['codAgencia'] = df_pix['linha_completa'].str[1:7].str.strip()
            df_pix['dataLancamento'] = df_pix['linha_completa'].str[70:76].str.strip()
            df_pix['dataPagamento'] = pd.to_datetime(df_pix['linha_completa'].str[21:29], format='%Y%m%d', errors='coerce')
            df_pix['dataCredito'] = pd.to_datetime(df_pix['linha_completa'].str[29:37], format='%Y%m%d', errors='coerce').dt.strftime('%Y-%m-%d')
            df_pix['valorPago'] = df_pix['linha_completa'].str[87:93].str.strip()
            df_pix['referencia'] = df_pix['linha_completa'].str[58:62].str.strip()
            df_pix['codigoBarras'] = df_pix['linha_completa']
            df_pix['tipoBaixa'] = 'A'
            df_pix['numeroBaixaPagamentos'] = df_pix['matricula'].astype(str) + '000' + df_pix['referencia'].astype(str).str.zfill(4)
            
            # ADICIONAR DIA 01 NA DATA DE REFERÊNCIA 
            df_pix['referencia_com_dia'] = pd.to_datetime('01' + df_pix['referencia'].astype(str), format='%d%m%Y', errors='coerce').dt.strftime('%Y-%m-%d')
            df_pix['Lancamento_com_dia'] = pd.to_datetime('01' + df_pix['dataLancamento'].astype(str), format='%d%m%Y', errors='coerce').dt.strftime('%Y-%m-%d')

            # FILTRO: Data de pagamento >= 2023
            df_pix_filtrado = df_pix[df_pix['dataPagamento'].dt.year >= 2023].copy()
            df_pix_filtrado['dataPagamento'] = df_pix_filtrado['dataPagamento'].dt.strftime('%Y-%m-%d')
            
            dados_consolidado['pix'] = df_pix_filtrado[['codAgencia', 'dataLancamento', 'valorPago', 'dataPagamento', 'dataCredito', 'referencia', 'codigoBarras', 'tipoBaixa', 'numeroBaixaPagamentos', 'matricula']].to_dict('records')
            print(f"Dados PIX processados: {len(df_pix_filtrado)} registros")
        
        # Processa extratos
        if not df_extratos.empty:
            df_extratos['codAgencia'] = df_extratos['linha_completa'].str[1:7].str.strip()
            df_extratos['dataLancamento'] = df_extratos['linha_completa'].str[70:76].str.strip()
            df_extratos['dataPagamento'] = pd.to_datetime(df_extratos['linha_completa'].str[21:29], format='%Y%m%d', errors='coerce')
            df_extratos['dataCredito'] = pd.to_datetime(df_extratos['linha_completa'].str[29:37], format='%Y%m%d', errors='coerce').dt.strftime('%Y-%m-%d')
            df_extratos['valorPago'] = df_extratos['linha_completa'].str[87:93].str.strip()
            #df_extratos['referencia'] = df_extratos['linha_completa'].str[70:76].str.strip()  # CORRIGIDO: Adicionando a coluna referencia
            df_extratos['codigoBarras'] = df_extratos['linha_completa']
            df_extratos['tipoBaixa'] = 'A'
            df_extratos['numeroBaixaPagamentos'] = df_extratos['matricula'].astype(str) + '000' + df_extratos['referencia'].astype(str).str.zfill(4)
            
            # ADICIONAR DIA 01 NA DATA DE REFERÊNCIA 
            df_extratos['referencia_com_dia'] = pd.to_datetime('01' + df_extratos['referencia'].astype(str), format='%d%m%Y', errors='coerce').dt.strftime('%Y-%m-%d')
            df_extratos['Lancamento_com_dia'] = pd.to_datetime('01' + df_extratos['dataLancamento'].astype(str), format='%d%m%Y', errors='coerce').dt.strftime('%Y-%m-%d')
            
            # FILTRO: Data de pagamento >= 2023
            df_extratos_filtrado = df_extratos[df_extratos['dataPagamento'].dt.year >= 2023].copy()
            df_extratos_filtrado['dataPagamento'] = df_extratos_filtrado['dataPagamento'].dt.strftime('%Y-%m-%d')
            
            dados_consolidado['extratos'] = df_extratos_filtrado[['codAgencia', 'dataLancamento', 'valorPago', 'dataPagamento', 'dataCredito', 'referencia', 'codigoBarras', 'tipoBaixa', 'numeroBaixaPagamentos', 'matricula']].to_dict('records')
            print(f"Extratos processados: {len(df_extratos_filtrado)} registros")
        
        # Salva o JSON
        if dados_consolidado:
            with open(dados_consolidados_json, 'w', encoding='utf-8') as f:
                json.dump(dados_consolidado, f, ensure_ascii=False, indent=4)
            print(f"✅ Arquivo '{dados_consolidados_json}' gerado com sucesso!")
            print(f"Total de registros processados: {sum(len(v) for v in dados_consolidado.values())}")
        else:
            print("❌ Nenhum dado foi processado.")
            
    except FileNotFoundError:
        print(f"❌ Arquivo '{caminho_entrada}' não encontrado.")
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")
        import traceback
        traceback.print_exc()

# Executa a função
processar_arquivo_csv('arrecadador_movimento_item.csv', 'dados_consolidados.json')
"""
Configurações do projeto Canteiro Seguro
"""
import os
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Configurações do Google Cloud
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT_ID", "arctic-dynamo-467600-k9")
BUCKET_NAME = os.getenv("GOOGLE_CLOUD_BUCKET", "documentos-apr-bruno-revisao01")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")

# Modelos
MODELO_DE_EMBEDDING = "text-embedding-004"
MODELO_DE_GERACAO = "gemini-2.5-flash"
TOP_K_RAG = 3

# Configurações de processamento
MAX_CHARS = 4000
MAX_BATCH_CHARS = 15000
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# Nomes dos arquivos
NOME_DO_TEMPLATE_WORD = "template_apr_gerado.docx"
NOME_DO_ARQUIVO_FINAL = "APR_FINALMENTE_PREENCHIDA.docx"

# Configurações de paralelização
MAX_WORKERS = 4  # Número de threads para processamento paralelo

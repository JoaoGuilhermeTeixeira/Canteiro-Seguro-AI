"""
Exemplo de configuração local - copie para config_local.py e ajuste os valores
"""
# Configurações do Google Cloud
PROJECT_ID = "seu-projeto-id-aqui"
BUCKET_NAME = "seu-bucket-name-aqui"
LOCATION = "us-central1"

# Caminho para o arquivo de credenciais JSON do Google Cloud
CREDENTIALS_PATH = "caminho/para/sua/credencial.json"

# Configurações de processamento (opcional - sobrescreve config.py)
MAX_WORKERS = 4
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K_RAG = 3

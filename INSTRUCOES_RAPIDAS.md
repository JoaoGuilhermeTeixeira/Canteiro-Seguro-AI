# 🚀 Instruções Rápidas - Canteiro Seguro

## ⚡ Instalação e Execução (Windows)

1. **Instalar dependências:**
   ```cmd
   install.bat
   ```

2. **Executar aplicação:**
   ```cmd
   run.bat
   ```

3. **Acessar:** http://localhost:8501

## ⚡ Instalação e Execução (Linux/Mac)

1. **Tornar scripts executáveis:**
   ```bash
   chmod +x install.sh run.sh
   ```

2. **Instalar dependências:**
   ```bash
   ./install.sh
   ```

3. **Executar aplicação:**
   ```bash
   ./run.sh
   ```

4. **Acessar:** http://localhost:8501

## 🔧 Configuração Inicial

### 1. Credenciais Google Cloud

1. Acesse: https://console.cloud.google.com/
2. Crie/selecione um projeto
3. Habilite: Vertex AI API + Cloud Storage API
4. Crie conta de serviço com permissões
5. Baixe arquivo JSON de credenciais
6. Coloque na pasta do projeto

### 2. Documentos de Referência

1. Coloque PDFs de normas no seu bucket do Google Cloud
2. O sistema processará automaticamente

### 3. Configuração do Projeto

Edite `config.py`:
```python
PROJECT_ID = "seu-projeto-id"
BUCKET_NAME = "seu-bucket-name"
```

## 🎯 Como Usar

1. **Inicializar:** Configure credenciais na barra lateral → "Inicializar Sistema"
2. **Gerar APR:** Descreva a atividade → "Gerar APR"
3. **Baixar:** Documento Word ou JSON gerado automaticamente

## 🐛 Teste do Sistema

```bash
python test_system.py
```

## 📁 Estrutura do Projeto

```
canteiro_seguro/
├── app.py                    # Interface Streamlit
├── canteiro_seguro_core.py   # Lógica principal
├── config.py                 # Configurações
├── requirements.txt          # Dependências
├── install.bat/.sh          # Instaladores
├── run.bat/.sh              # Executores
├── test_system.py           # Teste do sistema
└── README.md                # Documentação completa
```

## ⚠️ Solução Rápida de Problemas

- **Erro de credenciais:** Verifique caminho do arquivo JSON
- **Erro de bucket:** Verifique se bucket existe e tem PDFs
- **Erro de memória:** Reduza MAX_WORKERS em config.py
- **Dependências:** Execute install.bat/.sh novamente

## 🆘 Suporte

- Consulte README.md para documentação completa
- Execute test_system.py para diagnóstico
- Verifique logs na interface Streamlit

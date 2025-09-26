#!/bin/bash

echo "========================================"
echo "    CANTEIRO SEGURO - INSTALAÇÃO"
echo "========================================"
echo

echo "[1/4] Criando ambiente virtual..."
python3 -m venv venv
if [ $? -ne 0 ]; then
    echo "ERRO: Falha ao criar ambiente virtual"
    exit 1
fi

echo "[2/4] Ativando ambiente virtual..."
source venv/bin/activate

echo "[3/4] Instalando dependências..."
pip install --upgrade pip
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERRO: Falha ao instalar dependências"
    exit 1
fi

echo "[4/4] Configurando credenciais..."
echo
echo "IMPORTANTE: Configure suas credenciais do Google Cloud:"
echo "1. Baixe o arquivo JSON de credenciais do Google Cloud Console"
echo "2. Coloque o arquivo na pasta do projeto"
echo "3. Anote o caminho completo do arquivo"
echo

echo "========================================"
echo "    INSTALAÇÃO CONCLUÍDA!"
echo "========================================"
echo
echo "Para executar o sistema:"
echo "1. Ative o ambiente: source venv/bin/activate"
echo "2. Execute: python app.py"
echo "3. Acesse: http://localhost:8501"
echo

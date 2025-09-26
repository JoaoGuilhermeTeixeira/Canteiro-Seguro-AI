#!/bin/bash

echo "========================================"
echo "    CANTEIRO SEGURO - EXECUÇÃO"
echo "========================================"
echo

echo "Ativando ambiente virtual..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "ERRO: Ambiente virtual não encontrado. Execute install.sh primeiro."
    exit 1
fi

echo "Iniciando aplicação Streamlit..."
echo
echo "A aplicação será aberta em: http://localhost:8501"
echo "Para parar, pressione Ctrl+C"
echo

streamlit run app.py

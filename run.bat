@echo off
echo ========================================
echo    CANTEIRO SEGURO - EXECUCAO
echo ========================================
echo.

echo Ativando ambiente virtual...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERRO: Ambiente virtual nao encontrado. Execute install.bat primeiro.
    pause
    exit /b 1
)

echo Iniciando aplicacao Streamlit...
echo.
echo A aplicacao sera aberta em: http://localhost:8501
echo Para parar, pressione Ctrl+C
echo.

streamlit run app.py

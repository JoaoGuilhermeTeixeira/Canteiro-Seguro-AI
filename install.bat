@echo off
echo ========================================
echo    CANTEIRO SEGURO - INSTALACAO
echo ========================================
echo.

echo [1/4] Criando ambiente virtual...
python -m venv venv
if errorlevel 1 (
    echo ERRO: Falha ao criar ambiente virtual
    pause
    exit /b 1
)

echo [2/4] Ativando ambiente virtual...
call venv\Scripts\activate.bat

echo [3/4] Instalando dependencias...
pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo ERRO: Falha ao instalar dependencias
    pause
    exit /b 1
)

echo [4/4] Configurando credenciais...
echo.
echo IMPORTANTE: Configure suas credenciais do Google Cloud:
echo 1. Baixe o arquivo JSON de credenciais do Google Cloud Console
echo 2. Coloque o arquivo na pasta do projeto
echo 3. Anote o caminho completo do arquivo
echo.

echo ========================================
echo    INSTALACAO CONCLUIDA!
echo ========================================
echo.
echo Para executar o sistema:
echo 1. Ative o ambiente: venv\Scripts\activate.bat
echo 2. Execute: python app.py
echo 3. Acesse: http://localhost:8501
echo.
pause

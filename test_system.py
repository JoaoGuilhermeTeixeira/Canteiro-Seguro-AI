"""
Script de teste para verificar se o sistema está funcionando corretamente
"""
import sys
import os

def test_imports():
    """Testa se todas as importações estão funcionando"""
    print("🔍 Testando importações...")
    
    try:
        import streamlit
        print("✅ Streamlit: OK")
    except ImportError as e:
        print(f"❌ Streamlit: {e}")
        return False
    
    try:
        import google.cloud.aiplatform
        print("✅ Google Cloud AI Platform: OK")
    except ImportError as e:
        print(f"❌ Google Cloud AI Platform: {e}")
        return False
    
    try:
        import vertexai
        print("✅ Vertex AI: OK")
    except ImportError as e:
        print(f"❌ Vertex AI: {e}")
        return False
    
    try:
        import numpy
        print("✅ NumPy: OK")
    except ImportError as e:
        print(f"❌ NumPy: {e}")
        return False
    
    try:
        import sklearn
        print("✅ Scikit-learn: OK")
    except ImportError as e:
        print(f"❌ Scikit-learn: {e}")
        return False
    
    try:
        import docx
        print("✅ Python-docx: OK")
    except ImportError as e:
        print(f"❌ Python-docx: {e}")
        return False
    
    try:
        import pypdf
        print("✅ PyPDF: OK")
    except ImportError as e:
        print(f"❌ PyPDF: {e}")
        return False
    
    try:
        import langchain
        print("✅ LangChain: OK")
    except ImportError as e:
        print(f"❌ LangChain: {e}")
        return False
    
    return True

def test_config():
    """Testa se os arquivos de configuração existem"""
    print("\n🔍 Testando configurações...")
    
    if os.path.exists("config.py"):
        print("✅ config.py: OK")
    else:
        print("❌ config.py: Arquivo não encontrado")
        return False
    
    if os.path.exists("requirements.txt"):
        print("✅ requirements.txt: OK")
    else:
        print("❌ requirements.txt: Arquivo não encontrado")
        return False
    
    return True

def test_core_modules():
    """Testa se os módulos principais podem ser importados"""
    print("\n🔍 Testando módulos principais...")
    
    try:
        from canteiro_seguro_core import CanteiroSeguroCore
        print("✅ CanteiroSeguroCore: OK")
    except ImportError as e:
        print(f"❌ CanteiroSeguroCore: {e}")
        return False
    
    try:
        import config
        print("✅ config: OK")
    except ImportError as e:
        print(f"❌ config: {e}")
        return False
    
    return True

def main():
    """Função principal de teste"""
    print("=" * 50)
    print("    CANTEIRO SEGURO - TESTE DO SISTEMA")
    print("=" * 50)
    
    all_tests_passed = True
    
    # Teste 1: Importações
    if not test_imports():
        all_tests_passed = False
    
    # Teste 2: Configurações
    if not test_config():
        all_tests_passed = False
    
    # Teste 3: Módulos principais
    if not test_core_modules():
        all_tests_passed = False
    
    print("\n" + "=" * 50)
    if all_tests_passed:
        print("🎉 TODOS OS TESTES PASSARAM!")
        print("O sistema está pronto para uso.")
        print("\nPara executar:")
        print("- Windows: run.bat")
        print("- Linux/Mac: ./run.sh")
        print("- Manual: streamlit run app.py")
    else:
        print("❌ ALGUNS TESTES FALHARAM!")
        print("Verifique as dependências e configurações.")
        print("\nPara instalar dependências:")
        print("- Windows: install.bat")
        print("- Linux/Mac: ./install.sh")
        print("- Manual: pip install -r requirements.txt")
    print("=" * 50)

if __name__ == "__main__":
    main()

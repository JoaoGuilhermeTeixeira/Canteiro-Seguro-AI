"""
Canteiro Seguro - Interface Streamlit
Sistema de geração de APR (Análise Preliminar de Risco) com IA
"""
import streamlit as st
import os
import json
import tempfile
from datetime import datetime
import logging
from typing import Dict, Any

# Importar o core do sistema
from canteiro_seguro_core import CanteiroSeguroCore
from config import *

# Configurar página
st.set_page_config(
    page_title="Canteiro Seguro - Gerador de APR",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 0.375rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 0.375rem;
        padding: 1rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Inicializar estado da sessão
if 'core_initialized' not in st.session_state:
    st.session_state.core_initialized = False
if 'apr_data' not in st.session_state:
    st.session_state.apr_data = None
if 'processing_status' not in st.session_state:
    st.session_state.processing_status = ""

def initialize_system():
    """Inicializa o sistema"""
    try:
        with st.spinner("Inicializando sistema..."):
            core = CanteiroSeguroCore()
            
            # Verificar credenciais
            credentials_path = st.session_state.get('credentials_path')
            if not credentials_path:
                st.error("❌ Caminho para credenciais não especificado")
                return None
            
            if not os.path.exists(credentials_path):
                st.error(f"❌ Arquivo de credenciais não encontrado: {credentials_path}")
                return None
            
            # Inicializar Google Cloud
            if not core.initialize_google_cloud(credentials_path):
                st.error("❌ Falha ao inicializar Google Cloud")
                return None
            
            # Carregar documentos
            if not core.load_documents_parallel():
                st.error("❌ Falha ao carregar documentos")
                return None
            
            # Gerar embeddings
            if not core.generate_embeddings_parallel():
                st.error("❌ Falha ao gerar embeddings")
                return None
            
            st.session_state.core = core
            st.session_state.core_initialized = True
            st.success("✅ Sistema inicializado com sucesso!")
            return core
            
    except Exception as e:
        st.error(f"❌ Erro ao inicializar sistema: {e}")
        return None

def main():
    """Função principal da aplicação"""
    
    # Cabeçalho
    st.markdown('<h1 class="main-header">🛡️ Canteiro Seguro</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Gerador Inteligente de APR com IA</p>', unsafe_allow_html=True)
    
    # Sidebar para configurações
    with st.sidebar:
        st.header("⚙️ Configurações")
        
        # Configurações do Google Cloud
        st.subheader("Google Cloud")
        credentials_path = st.text_input(
            "Caminho para credenciais JSON:",
            value=st.session_state.get('credentials_path', ''),
            help="Caminho para o arquivo de credenciais do Google Cloud"
        )
        
        if credentials_path:
            st.session_state.credentials_path = credentials_path
        
        # Botão de inicialização
        if st.button("🚀 Inicializar Sistema", type="primary"):
            initialize_system()
        
        # Status do sistema
        if st.session_state.core_initialized:
            st.success("✅ Sistema ativo")
            core = st.session_state.core
            
            # Métricas do sistema
            st.subheader("📊 Estatísticas")
            st.metric("Documentos carregados", len(set(chunk['source'] for chunk in core.all_chunks)))
            st.metric("Chunks processados", len(core.all_chunks))
            st.metric("Embeddings gerados", len(core.embeddings_array) if core.embeddings_array is not None else 0)
        else:
            st.warning("⚠️ Sistema não inicializado")
    
    # Conteúdo principal
    if not st.session_state.core_initialized:
        st.info("👈 Configure as credenciais do Google Cloud na barra lateral e inicialize o sistema.")
        return
    
    core = st.session_state.core
    
    # Tabs principais
    tab1, tab2, tab3 = st.tabs(["🏗️ Gerar APR", "📊 Análise", "⚙️ Configurações Avançadas"])
    
    with tab1:
        st.header("Gerar Análise Preliminar de Risco")
        
        # Formulário de entrada
        col1, col2 = st.columns([2, 1])
        
        with col1:
            tarefa = st.text_area(
                "Descreva a atividade/serviço:",
                placeholder="Ex: Instalação de andaime tubular para pintura externa em altura de 8 metros",
                height=100,
                help="Descreva detalhadamente a atividade para análise de riscos"
            )
        
        with col2:
            local = st.text_input(
                "Local da atividade:",
                value="Canteiro de obras",
                help="Local onde será realizada a atividade"
            )
            
            data_elaboracao = st.date_input(
                "Data de elaboração:",
                value=datetime.now().date()
            )
        
        # Botão de geração
        if st.button("🔍 Gerar APR", type="primary", disabled=not tarefa.strip()):
            if not tarefa.strip():
                st.warning("⚠️ Por favor, descreva a atividade.")
                return
            
            # Barra de progresso
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            try:
                # Atualizar status
                status_text.text("🔄 Gerando APR...")
                progress_bar.progress(20)
                
                # Gerar APR
                apr_data = core.generate_apr(tarefa, local)
                apr_data["data_elaboracao"] = data_elaboracao.strftime("%d/%m/%Y")
                
                # Atualizar progresso
                progress_bar.progress(80)
                status_text.text("📝 Salvando dados...")
                
                # Salvar na sessão
                st.session_state.apr_data = apr_data
                
                # Concluir
                progress_bar.progress(100)
                status_text.text("✅ APR gerada com sucesso!")
                
                st.success("🎉 APR gerada com sucesso!")
                
            except Exception as e:
                st.error(f"❌ Erro ao gerar APR: {e}")
                progress_bar.empty()
                status_text.empty()
        
        # Exibir resultados
        if st.session_state.apr_data:
            apr_data = st.session_state.apr_data
            
            st.header("📋 Resultado da APR")
            
            # Informações básicas
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Título", apr_data.get("titulo_apr", "N/A"))
            with col2:
                st.metric("Local", apr_data.get("local", "N/A"))
            with col3:
                st.metric("Data", apr_data.get("data_elaboracao", "N/A"))
            
            # Tabela de riscos
            st.subheader("⚠️ Etapas, Riscos e Medidas de Controle")
            
            etapas = apr_data.get("etapas_e_riscos", [])
            if etapas:
                for i, etapa in enumerate(etapas, 1):
                    with st.expander(f"Etapa {i}: {etapa.get('etapa_tarefa', 'N/A')}"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.write("**Perigos Identificados:**")
                            for perigo in etapa.get("perigos_identificados", []):
                                st.write(f"• {perigo}")
                            
                            st.write("**Riscos Associados:**")
                            for risco in etapa.get("riscos_associados", []):
                                st.write(f"• {risco}")
                        
                        with col2:
                            st.write("**Medidas de Controle:**")
                            for medida in etapa.get("medidas_de_controle_recomendadas", []):
                                st.write(f"• {medida}")
                            
                            st.write("**Classificação do Risco:**")
                            risco_class = etapa.get("classificacao_risco_residual", "N/A")
                            if risco_class == "Alto":
                                st.error(f"🔴 {risco_class}")
                            elif risco_class == "Médio":
                                st.warning(f"🟡 {risco_class}")
                            else:
                                st.success(f"🟢 {risco_class}")
            else:
                st.warning("Nenhuma etapa de risco identificada.")
            
            # EPIs
            st.subheader("🦺 Equipamentos de Proteção Individual")
            epis = apr_data.get("epis_obrigatorios", [])
            if epis:
                for epi in epis:
                    st.write(f"• {epi}")
            else:
                st.warning("Nenhum EPI especificado.")
            
            # Procedimentos de emergência
            st.subheader("🚨 Procedimentos de Emergência")
            procedimentos = apr_data.get("procedimentos_emergencia", "N/A")
            st.write(procedimentos)
            
            # Botões de ação
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("📄 Gerar Documento Word"):
                    try:
                        with st.spinner("Gerando documento Word..."):
                            output_path = core.generate_word_document(apr_data)
                            st.success(f"✅ Documento gerado: {output_path}")
                    except Exception as e:
                        st.error(f"❌ Erro ao gerar documento: {e}")
            
            with col2:
                # Download do JSON
                json_str = json.dumps(apr_data, indent=2, ensure_ascii=False)
                st.download_button(
                    label="💾 Baixar JSON",
                    data=json_str,
                    file_name=f"apr_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            
            with col3:
                if st.button("🔄 Gerar Nova APR"):
                    st.session_state.apr_data = None
                    st.rerun()
    
    with tab2:
        st.header("📊 Análise do Sistema")
        
        if st.session_state.core_initialized:
            core = st.session_state.core
            
            # Estatísticas dos documentos
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total de Chunks", len(core.all_chunks))
            
            with col2:
                st.metric("Documentos Processados", len(set(chunk['source'] for chunk in core.all_chunks)))
            
            with col3:
                st.metric("Embeddings Gerados", len(core.embeddings_array) if core.embeddings_array is not None else 0)
            
            # Distribuição de tamanhos de chunks
            if core.all_chunks:
                chunk_sizes = [len(chunk['content']) for chunk in core.all_chunks]
                
                st.subheader("Distribuição de Tamanhos de Chunks")
                st.bar_chart(chunk_sizes[:20])  # Mostrar apenas os primeiros 20 para performance
                
                # Estatísticas detalhadas
                st.subheader("Estatísticas Detalhadas")
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Tamanho médio:** {sum(chunk_sizes) / len(chunk_sizes):.0f} caracteres")
                    st.write(f"**Tamanho mínimo:** {min(chunk_sizes)} caracteres")
                    st.write(f"**Tamanho máximo:** {max(chunk_sizes)} caracteres")
                
                with col2:
                    st.write(f"**Total de caracteres:** {sum(chunk_sizes):,}")
                    st.write(f"**Chunks > 1000 chars:** {sum(1 for size in chunk_sizes if size > 1000)}")
                    st.write(f"**Chunks < 500 chars:** {sum(1 for size in chunk_sizes if size < 500)}")
        else:
            st.info("Inicialize o sistema para ver as análises.")
    
    with tab3:
        st.header("⚙️ Configurações Avançadas")
        
        st.subheader("Configurações de Processamento")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.number_input(
                "Máximo de workers paralelos:",
                min_value=1,
                max_value=16,
                value=MAX_WORKERS,
                help="Número de threads para processamento paralelo"
            )
            
            st.number_input(
                "Tamanho do chunk:",
                min_value=100,
                max_value=2000,
                value=CHUNK_SIZE,
                help="Tamanho dos chunks de texto"
            )
        
        with col2:
            st.number_input(
                "Sobreposição de chunks:",
                min_value=0,
                max_value=200,
                value=CHUNK_OVERLAP,
                help="Sobreposição entre chunks adjacentes"
            )
            
            st.number_input(
                "Top K para RAG:",
                min_value=1,
                max_value=10,
                value=TOP_K_RAG,
                help="Número de chunks mais relevantes para recuperação"
            )
        
        st.subheader("Configurações do Google Cloud")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.text_input("Project ID:", value=PROJECT_ID, disabled=True)
            st.text_input("Bucket Name:", value=BUCKET_NAME, disabled=True)
        
        with col2:
            st.text_input("Location:", value=LOCATION, disabled=True)
            st.text_input("Modelo de Embedding:", value=MODELO_DE_EMBEDDING, disabled=True)
        
        st.info("💡 Para alterar essas configurações, edite o arquivo `config.py`")

if __name__ == "__main__":
    main()

"""
Canteiro Seguro - Demonstração do Sistema
Versão simplificada para demonstração sem dependências do Google Cloud
"""
import streamlit as st
import json
import os
from datetime import datetime
from typing import Dict, Any
from pdf_generator import APRPDFGenerator

# Configurar página
st.set_page_config(
    page_title="Canteiro Seguro - Demo",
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
if 'apr_data' not in st.session_state:
    st.session_state.apr_data = None

def generate_demo_apr(tarefa: str, local: str) -> Dict[str, Any]:
    """Gera uma APR de demonstração baseada na atividade com análise detalhada e profissional"""
    
    # Análise detalhada baseada em palavras-chave
    atividade_lower = tarefa.lower()
    
    # Determinar tipo de atividade com análise mais profunda
    if any(palavra in atividade_lower for palavra in ['altura', 'andaime', 'escada', 'elevado', 'elevação', 'trabalho em altura', 'plataforma']):
        tipo_atividade = "altura"
        classificacao_risco = "Alto"
        epis_base = [
            "Capacete de segurança com jugular (NR 6)",
            "Cinto de segurança tipo paraquedista (NR 35)",
            "Talabarte duplo com trava automática (NR 35)",
            "Botas de segurança com solado antiderrapante (NR 6)",
            "Luvas de segurança (NR 6)",
            "Óculos de proteção (NR 6)",
            "Roupa de trabalho de alta visibilidade (NR 6)"
        ]
    elif any(palavra in atividade_lower for palavra in ['confinado', 'espaço confinado', 'tanque', 'silo', 'confinamento', 'vaso', 'recipiente']):
        tipo_atividade = "confinado"
        classificacao_risco = "Alto"
        epis_base = [
            "Detector de gases multigás (NR 33)",
            "Máscara com filtro para gases tóxicos (NR 6)",
            "Cinturão de segurança com cabo de resgate (NR 33)",
            "Capacete de segurança (NR 6)",
            "Botas de segurança antiderrapantes (NR 6)",
            "Luvas de proteção química (NR 6)",
            "Roupa de proteção química (NR 6)"
        ]
    elif any(palavra in atividade_lower for palavra in ['elétrico', 'eletricidade', 'energia', 'cabo', 'painel', 'instalação elétrica', 'manutenção elétrica']):
        tipo_atividade = "eletrico"
        classificacao_risco = "Médio"
        epis_base = [
            "Capacete de segurança (NR 6)",
            "Botas dielétricas (NR 10)",
            "Luvas dielétricas classe 00 (NR 10)",
            "Óculos de proteção (NR 6)",
            "Cinto de segurança (NR 6)",
            "Ferramentas isoladas (NR 10)",
            "Roupa de trabalho não condutiva (NR 10)"
        ]
    elif any(palavra in atividade_lower for palavra in ['solda', 'corte', 'chama', 'fogo', 'soldagem', 'corte a quente', 'oxiacetileno']):
        tipo_atividade = "solda"
        classificacao_risco = "Médio"
        epis_base = [
            "Capacete de segurança (NR 6)",
            "Máscara de solda com filtro apropriado (NR 6)",
            "Avental de couro resistente ao calor (NR 6)",
            "Luvas de solda de couro (NR 6)",
            "Botas de segurança com cano alto (NR 6)",
            "Óculos de proteção com filtro UV (NR 6)",
            "Roupa de trabalho de algodão (NR 6)"
        ]
    elif any(palavra in atividade_lower for palavra in ['escavação', 'escavar', 'vala', 'trincheira', 'escavadeira']):
        tipo_atividade = "escavacao"
        classificacao_risco = "Alto"
        epis_base = [
            "Capacete de segurança (NR 6)",
            "Botas de segurança (NR 6)",
            "Luvas de proteção (NR 6)",
            "Óculos de proteção (NR 6)",
            "Roupa de alta visibilidade (NR 6)",
            "Cinto de segurança (NR 6)"
        ]
    else:
        tipo_atividade = "geral"
        classificacao_risco = "Baixo"
        epis_base = [
            "Capacete de segurança (NR 6)",
            "Botas de segurança (NR 6)",
            "Luvas de proteção (NR 6)",
            "Óculos de proteção (NR 6)",
            "Roupa de trabalho adequada (NR 6)"
        ]
    
    # Gerar etapas baseadas no tipo de atividade com análise detalhada
    etapas = []
    
    if tipo_atividade == "altura":
        etapas = [
            {
                "etapa_tarefa": "Planejamento e preparação do local de trabalho",
                "perigos_identificados": [
                    "Queda de altura superior a 2 metros",
                    "Objetos em queda livre",
                    "Instabilidade do solo ou estrutura de apoio",
                    "Condições climáticas adversas (vento, chuva)",
                    "Falta de sinalização adequada",
                    "Presença de obstáculos na área de trabalho"
                ],
                "riscos_associados": [
                    "Queda de altura com lesões graves ou fatais (NR 35)",
                    "Impacto por objetos em queda com lesões traumáticas",
                    "Instabilidade do equipamento causando acidentes",
                    "Exposição a condições climáticas perigosas",
                    "Colisão com obstáculos ou estruturas",
                    "Lesões por esforço repetitivo durante montagem"
                ],
                "medidas_de_controle_recomendadas": [
                    "Verificar estabilidade do solo e capacidade de carga - NR 18.13.1",
                    "Sinalizar área de risco com barreiras e placas - NR 18.15.1",
                    "Inspeção prévia do equipamento por profissional habilitado - NR 18.13.2",
                    "Análise das condições climáticas antes do início dos trabalhos - NR 35.2.1",
                    "Implementar sistema de ancoragem certificado - NR 35.3.1",
                    "Treinamento específico em trabalho em altura - NR 35.4.1",
                    "Estabelecer procedimento de trabalho seguro - NR 35.5.1"
                ],
                "classificacao_risco_residual": "Alto"
            },
            {
                "etapa_tarefa": "Montagem e instalação do equipamento",
                "perigos_identificados": [
                    "Queda de altura durante montagem",
                    "Movimentação inadequada de cargas pesadas",
                    "Ferramentas e equipamentos em queda",
                    "Falha estrutural do equipamento",
                    "Erro humano na montagem",
                    "Exposição a energias perigosas"
                ],
                "riscos_associados": [
                    "Queda fatal de altura superior a 2 metros",
                    "Lesões por impacto de objetos em queda",
                    "Cortes e contusões por ferramentas",
                    "Lesões por esforço excessivo",
                    "Acidentes por falha estrutural",
                    "Choque elétrico ou outras energias perigosas"
                ],
                "medidas_de_controle_recomendadas": [
                    "Uso obrigatório de EPIs certificados - NR 6.6.1",
                    "Sistema de ancoragem duplo com trava automática - NR 35.3.2",
                    "Trabalho em equipe com comunicação constante - NR 18.15.2",
                    "Inspeção contínua durante montagem - NR 18.13.3",
                    "Procedimento de bloqueio de energias perigosas - NR 10.8.1",
                    "Capacitação específica para montagem - NR 35.4.2",
                    "Supervisão por profissional habilitado - NR 35.5.2"
                ],
                "classificacao_risco_residual": "Alto"
            },
            {
                "etapa_tarefa": "Execução da atividade principal",
                "perigos_identificados": [
                    "Queda de altura durante execução",
                    "Fadiga e perda de concentração",
                    "Condições climáticas adversas",
                    "Falha de equipamentos de proteção",
                    "Movimentação inadequada de materiais",
                    "Exposição prolongada ao risco"
                ],
                "riscos_associados": [
                    "Queda fatal por falha de proteção",
                    "Lesões por fadiga e erro humano",
                    "Acidentes por condições climáticas",
                    "Lesões por falha de EPIs",
                    "Acidentes por manuseio inadequado",
                    "Doenças ocupacionais por exposição"
                ],
                "medidas_de_controle_recomendadas": [
                    "Monitoramento contínuo das condições de trabalho - NR 35.2.2",
                    "Pausas regulares para descanso - NR 17.5.1",
                    "Inspeção diária dos EPIs - NR 6.6.2",
                    "Procedimento de parada por condições adversas - NR 35.5.3",
                    "Rotatividade de trabalhadores - NR 17.5.2",
                    "Comunicação constante entre equipe - NR 18.15.3",
                    "Plano de emergência específico - NR 35.6.1"
                ],
                "classificacao_risco_residual": "Alto"
            }
        ]
    elif tipo_atividade == "confinado":
        etapas = [
            {
                "etapa_tarefa": "Análise preliminar e preparação do espaço confinado",
                "perigos_identificados": [
                    "Atmosfera perigosa com deficiência de oxigênio",
                    "Presença de gases tóxicos ou inflamáveis",
                    "Risco de explosão ou incêndio",
                    "Contaminação química ou biológica",
                    "Estrutura instável ou colapso",
                    "Presença de energias perigosas"
                ],
                "riscos_associados": [
                    "Asfixia por deficiência de oxigênio (NR 33)",
                    "Intoxicação aguda por gases tóxicos",
                    "Morte por inalação de vapores perigosos",
                    "Explosão com lesões graves ou fatais",
                    "Contaminação química com efeitos crônicos",
                    "Soterramento por colapso estrutural"
                ],
                "medidas_de_controle_recomendadas": [
                    "Medição contínua de gases com detector multigás - NR 33.3.1",
                    "Ventilação forçada com equipamento certificado - NR 33.3.2",
                    "Permissão de entrada e trabalho (PET) - NR 33.4.1",
                    "Análise de riscos específica do ambiente - NR 33.2.1",
                    "Bloqueio e etiquetagem de energias perigosas - NR 10.8.1",
                    "Treinamento específico em espaços confinados - NR 33.5.1",
                    "Equipe de resgate treinada e equipada - NR 33.6.1"
                ],
                "classificacao_risco_residual": "Alto"
            },
            {
                "etapa_tarefa": "Entrada e execução da atividade no espaço confinado",
                "perigos_identificados": [
                    "Mudança na atmosfera durante execução",
                    "Acidentes com ferramentas e equipamentos",
                    "Queda de materiais ou ferramentas",
                    "Falha nos equipamentos de proteção",
                    "Perda de comunicação com equipe externa",
                    "Fadiga e estresse térmico"
                ],
                "riscos_associados": [
                    "Asfixia por mudança atmosférica",
                    "Lesões graves por ferramentas",
                    "Impacto por objetos em queda",
                    "Intoxicação por falha de proteção",
                    "Isolamento e impossibilidade de resgate",
                    "Estresse térmico e desidratação"
                ],
                "medidas_de_controle_recomendadas": [
                    "Monitoramento contínuo da atmosfera - NR 33.3.3",
                    "Equipe de resgate posicionada externamente - NR 33.6.2",
                    "Comunicação constante via rádio - NR 33.7.1",
                    "Inspeção contínua dos equipamentos - NR 33.8.1",
                    "Procedimento de evacuação de emergência - NR 33.9.1",
                    "Rotatividade de trabalhadores - NR 17.5.2",
                    "Plano de emergência específico - NR 33.10.1"
                ],
                "classificacao_risco_residual": "Alto"
            },
            {
                "etapa_tarefa": "Saída e encerramento do trabalho",
                "perigos_identificados": [
                    "Acidentes durante saída do espaço",
                    "Falta de verificação final do ambiente",
                    "Abandono de ferramentas ou materiais",
                    "Falha na comunicação de encerramento",
                    "Exposição residual a contaminantes",
                    "Fadiga e pressa para finalizar"
                ],
                "riscos_associados": [
                    "Lesões durante procedimento de saída",
                    "Contaminação residual não identificada",
                    "Acidentes por ferramentas abandonadas",
                    "Falha na comunicação de segurança",
                    "Exposição prolongada a contaminantes",
                    "Erro humano por fadiga"
                ],
                "medidas_de_controle_recomendadas": [
                    "Procedimento padronizado de saída - NR 33.11.1",
                    "Verificação final do ambiente - NR 33.12.1",
                    "Inventário completo de ferramentas - NR 33.13.1",
                    "Comunicação formal de encerramento - NR 33.14.1",
                    "Descontaminação adequada - NR 33.15.1",
                    "Relatório detalhado da atividade - NR 33.16.1",
                    "Análise de lições aprendidas - NR 33.17.1"
                ],
                "classificacao_risco_residual": "Alto"
            }
        ]
    elif tipo_atividade == "eletrico":
        etapas = [
            {
                "etapa_tarefa": "Planejamento e análise do sistema elétrico",
                "perigos_identificados": [
                    "Energia elétrica ativa não controlada",
                    "Arcos elétricos e explosões",
                    "Campo elétrico e magnético",
                    "Ferramentas inadequadas ou danificadas",
                    "Condições climáticas adversas",
                    "Falta de sinalização adequada"
                ],
                "riscos_associados": [
                    "Choque elétrico com lesões graves ou fatais (NR 10)",
                    "Queimaduras por arco elétrico",
                    "Explosão com projeção de partículas",
                    "Lesões por ferramentas inadequadas",
                    "Acidentes por condições climáticas",
                    "Confusão por falta de sinalização"
                ],
                "medidas_de_controle_recomendadas": [
                    "Desenergização e bloqueio do sistema - NR 10.8.1",
                    "Verificação de ausência de tensão - NR 10.8.2",
                    "Sinalização e isolamento da área - NR 10.8.3",
                    "Uso de ferramentas isoladas certificadas - NR 10.8.4",
                    "Análise de riscos específica - NR 10.2.1",
                    "Treinamento específico em eletricidade - NR 10.8.5",
                    "Procedimento de trabalho seguro - NR 10.8.6"
                ],
                "classificacao_risco_residual": "Médio"
            },
            {
                "etapa_tarefa": "Execução da atividade elétrica",
                "perigos_identificados": [
                    "Reenergização acidental do sistema",
                    "Falha nos equipamentos de proteção",
                    "Erro humano na execução",
                    "Exposição a campos eletromagnéticos",
                    "Fadiga e perda de concentração",
                    "Condições inadequadas de trabalho"
                ],
                "riscos_associados": [
                    "Choque elétrico fatal por reenergização",
                    "Queimaduras por falha de proteção",
                    "Lesões por erro de procedimento",
                    "Efeitos biológicos por campos EMF",
                    "Acidentes por fadiga",
                    "Lesões por condições inadequadas"
                ],
                "medidas_de_controle_recomendadas": [
                    "Sistema de bloqueio duplo - NR 10.8.7",
                    "Inspeção contínua dos EPIs - NR 6.6.1",
                    "Supervisão por profissional habilitado - NR 10.8.8",
                    "Monitoramento de campos eletromagnéticos - NR 10.8.9",
                    "Pausas regulares para descanso - NR 17.5.1",
                    "Condições adequadas de iluminação - NR 17.3.1",
                    "Comunicação constante entre equipe - NR 10.8.10"
                ],
                "classificacao_risco_residual": "Médio"
            }
        ]
    elif tipo_atividade == "solda":
        etapas = [
            {
                "etapa_tarefa": "Preparação e montagem do equipamento de solda",
                "perigos_identificados": [
                    "Radiação ultravioleta e infravermelha",
                    "Fumaça e gases de soldagem",
                    "Chamas e faíscas",
                    "Ruído excessivo do equipamento",
                    "Ferramentas e equipamentos inadequados",
                    "Condições inadequadas de ventilação"
                ],
                "riscos_associados": [
                    "Queimaduras oculares por radiação UV (NR 6)",
                    "Intoxicação por gases de soldagem",
                    "Queimaduras por chamas e faíscas",
                    "Perda auditiva por ruído excessivo",
                    "Lesões por ferramentas inadequadas",
                    "Acidentes por ventilação inadequada"
                ],
                "medidas_de_controle_recomendadas": [
                    "Uso de máscara de solda com filtro apropriado - NR 6.6.1",
                    "Ventilação local exaustora - NR 15.3.1",
                    "Roupa de proteção resistente ao calor - NR 6.6.2",
                    "Proteção auditiva adequada - NR 6.6.3",
                    "Ferramentas certificadas para soldagem - NR 6.6.4",
                    "Sinalização da área de trabalho - NR 18.15.1",
                    "Treinamento específico em soldagem - NR 6.6.5"
                ],
                "classificacao_risco_residual": "Médio"
            },
            {
                "etapa_tarefa": "Execução da soldagem",
                "perigos_identificados": [
                    "Exposição prolongada à radiação",
                    "Acúmulo de gases tóxicos",
                    "Incêndio por faíscas",
                    "Fadiga visual e muscular",
                    "Falha nos equipamentos de proteção",
                    "Condições climáticas adversas"
                ],
                "riscos_associados": [
                    "Lesões oculares por exposição prolongada",
                    "Intoxicação por acúmulo de gases",
                    "Incêndio com lesões graves",
                    "Fadiga e erro humano",
                    "Lesões por falha de EPIs",
                    "Acidentes por condições adversas"
                ],
                "medidas_de_controle_recomendadas": [
                    "Monitoramento contínuo da exposição - NR 15.3.2",
                    "Ventilação forçada durante execução - NR 15.3.3",
                    "Extintor de incêndio próximo - NR 23.1.1",
                    "Pausas regulares para descanso - NR 17.5.1",
                    "Inspeção diária dos EPIs - NR 6.6.6",
                    "Procedimento de parada por condições adversas - NR 15.3.4",
                    "Rotatividade de trabalhadores - NR 17.5.2"
                ],
                "classificacao_risco_residual": "Médio"
            }
        ]
    elif tipo_atividade == "escavacao":
        etapas = [
            {
                "etapa_tarefa": "Análise do solo e preparação da escavação",
                "perigos_identificados": [
                    "Desmoronamento de taludes",
                    "Presença de redes subterrâneas",
                    "Água subterrânea e infiltração",
                    "Solo instável ou arenoso",
                    "Presença de contaminantes",
                    "Condições climáticas adversas"
                ],
                "riscos_associados": [
                    "Soterramento por desmoronamento (NR 18.13)",
                    "Choque elétrico por redes energizadas",
                    "Afogamento por água subterrânea",
                    "Deslizamento de solo instável",
                    "Contaminação química ou biológica",
                    "Acidentes por condições climáticas"
                ],
                "medidas_de_controle_recomendadas": [
                    "Análise geotécnica do solo - NR 18.13.1",
                    "Detecção de redes subterrâneas - NR 18.13.2",
                    "Sistema de drenagem adequado - NR 18.13.3",
                    "Taludes com inclinação segura - NR 18.13.4",
                    "Análise de contaminantes - NR 18.13.5",
                    "Procedimento para condições climáticas - NR 18.13.6",
                    "Treinamento específico em escavação - NR 18.13.7"
                ],
                "classificacao_risco_residual": "Alto"
            },
            {
                "etapa_tarefa": "Execução da escavação",
                "perigos_identificados": [
                    "Desmoronamento durante escavação",
                    "Queda de trabalhadores na vala",
                    "Acidentes com equipamentos",
                    "Exposição a contaminantes",
                    "Fadiga e perda de concentração",
                    "Falha nos sistemas de proteção"
                ],
                "riscos_associados": [
                    "Soterramento fatal durante execução",
                    "Queda com lesões graves",
                    "Acidentes com máquinas pesadas",
                    "Intoxicação por contaminantes",
                    "Erro humano por fadiga",
                    "Acidentes por falha de proteção"
                ],
                "medidas_de_controle_recomendadas": [
                    "Monitoramento contínuo dos taludes - NR 18.13.8",
                    "Proteção contra quedas na vala - NR 18.13.9",
                    "Operação segura de equipamentos - NR 18.13.10",
                    "Proteção respiratória adequada - NR 6.6.7",
                    "Pausas regulares para descanso - NR 17.5.1",
                    "Inspeção contínua dos sistemas - NR 18.13.11",
                    "Comunicação constante entre equipe - NR 18.15.1"
                ],
                "classificacao_risco_residual": "Alto"
            }
        ]
    else:
        etapas = [
            {
                "etapa_tarefa": "Preparação e organização do local de trabalho",
                "perigos_identificados": [
                    "Acidentes com ferramentas manuais",
                    "Queda de materiais e objetos",
                    "Exposição a ruído excessivo",
                    "Condições inadequadas de iluminação",
                    "Pisos escorregadios ou irregulares",
                    "Falta de sinalização adequada"
                ],
                "riscos_associados": [
                    "Cortes e lesões por ferramentas",
                    "Impacto por objetos em queda",
                    "Perda auditiva por ruído excessivo",
                    "Fadiga visual por iluminação inadequada",
                    "Quedas e escorregões",
                    "Confusão por falta de sinalização"
                ],
                "medidas_de_controle_recomendadas": [
                    "Uso de ferramentas adequadas e em bom estado - NR 6.6.1",
                    "Sinalização clara da área de trabalho - NR 18.15.1",
                    "Proteção auditiva adequada - NR 6.6.2",
                    "Iluminação adequada conforme NR 17 - NR 17.3.1",
                    "Pisos antiderrapantes e regulares - NR 18.15.2",
                    "Sinalização de segurança padronizada - NR 18.15.3",
                    "Treinamento em uso de ferramentas - NR 6.6.3"
                ],
                "classificacao_risco_residual": classificacao_risco
            },
            {
                "etapa_tarefa": "Execução da atividade principal",
                "perigos_identificados": [
                    "Acidentes com equipamentos e máquinas",
                    "Exposição a produtos químicos",
                    "Esforço físico excessivo",
                    "Fadiga e perda de concentração",
                    "Falha nos equipamentos de proteção",
                    "Condições inadequadas de trabalho"
                ],
                "riscos_associados": [
                    "Lesões por equipamentos e máquinas",
                    "Irritação da pele por produtos químicos",
                    "Lesões por esforço repetitivo",
                    "Erro humano por fadiga",
                    "Lesões por falha de EPIs",
                    "Acidentes por condições inadequadas"
                ],
                "medidas_de_controle_recomendadas": [
                    "Treinamento adequado em equipamentos - NR 1.7.1",
                    "Uso de EPIs certificados - NR 6.6.4",
                    "Pausas regulares para descanso - NR 17.5.1",
                    "Rotatividade de trabalhadores - NR 17.5.2",
                    "Inspeção contínua dos EPIs - NR 6.6.5",
                    "Condições adequadas de trabalho - NR 17.1.1",
                    "Supervisão por profissional habilitado - NR 1.7.2"
                ],
                "classificacao_risco_residual": classificacao_risco
            }
        ]
    
    # Procedimentos de emergência detalhados baseados no tipo
    if tipo_atividade == "altura":
        procedimentos = """PROCEDIMENTOS DE EMERGÊNCIA PARA TRABALHO EM ALTURA:

1. IMEDIATO (0-2 minutos):
   - Acionar brigada de emergência interna imediatamente
   - Isolar a área de risco com sinalização adequada
   - Verificar se há vítimas e localizar trabalhadores
   - Não movimentar vítimas sem avaliação médica

2. PRIMEIROS SOCORROS (2-5 minutos):
   - Aplicar primeiros socorros conforme treinamento
   - Manter vítima imóvel se suspeita de lesão na coluna
   - Controlar hemorragias e manter vias aéreas livres
   - Monitorar sinais vitais até chegada do socorro

3. ACIONAMENTO EXTERNO (5-10 minutos):
   - Acionar Corpo de Bombeiros (193) para resgate em altura
   - Acionar SAMU (192) para atendimento médico
   - Informar local exato e tipo de acidente
   - Manter comunicação constante com equipe de resgate

4. PÓS-ACIDENTE:
   - Preservar local do acidente para investigação
   - Documentar todas as ações tomadas
   - Apoiar vítimas e familiares
   - Realizar análise de causa raiz do acidente

CONTATOS DE EMERGÊNCIA:
- Bombeiros: 193
- SAMU: 192
- Brigada Interna: [Número interno]
- Supervisor: [Nome e contato]"""
    
    elif tipo_atividade == "confinado":
        procedimentos = """PROCEDIMENTOS DE EMERGÊNCIA PARA ESPAÇOS CONFINADOS:

1. IMEDIATO (0-2 minutos):
   - NÃO ENTRAR no espaço confinado sem equipamento de resgate
   - Acionar brigada de emergência interna imediatamente
   - Verificar se há vítimas através de comunicação
   - Isolar completamente a área de risco

2. RESGATE ESPECIALIZADO (2-10 minutos):
   - Acionar equipe de resgate em espaços confinados
   - Acionar Corpo de Bombeiros (193) - especialistas em resgate
   - Acionar SAMU (192) para atendimento médico especializado
   - Manter comunicação constante com vítimas se possível

3. ATENDIMENTO MÉDICO (10-20 minutos):
   - Aplicar primeiros socorros específicos para intoxicação
   - Verificar sinais vitais e nível de consciência
   - Preparar para descontaminação se necessário
   - Monitorar até chegada do socorro especializado

4. PÓS-ACIDENTE:
   - Descontaminação adequada de equipamentos e área
   - Investigação técnica do acidente
   - Revisão dos procedimentos de entrada
   - Apoio psicológico para equipe e familiares

CONTATOS DE EMERGÊNCIA:
- Bombeiros: 193 (especialistas em resgate)
- SAMU: 192
- Brigada Interna: [Número interno]
- Supervisor: [Nome e contato]"""
    
    elif tipo_atividade == "eletrico":
        procedimentos = """PROCEDIMENTOS DE EMERGÊNCIA PARA ATIVIDADES ELÉTRICAS:

1. IMEDIATO (0-1 minuto):
   - NÃO TOCAR na vítima se ainda estiver em contato com energia
   - Desenergizar o sistema imediatamente se possível
   - Acionar brigada de emergência interna
   - Isolar a área com sinalização de perigo elétrico

2. RESGATE SEGURO (1-3 minutos):
   - Usar equipamentos isolantes para resgate
   - Verificar ausência de tensão antes de tocar na vítima
   - Acionar Corpo de Bombeiros (193) se necessário
   - Acionar SAMU (192) para atendimento médico

3. PRIMEIROS SOCORROS (3-5 minutos):
   - Aplicar primeiros socorros específicos para choque elétrico
   - Verificar queimaduras e lesões internas
   - Manter vítima aquecida e confortável
   - Monitorar sinais vitais constantemente

4. PÓS-ACIDENTE:
   - Investigação técnica do sistema elétrico
   - Verificação de todos os equipamentos
   - Revisão dos procedimentos de bloqueio
   - Treinamento adicional se necessário

CONTATOS DE EMERGÊNCIA:
- Bombeiros: 193
- SAMU: 192
- Brigada Interna: [Número interno]
- Supervisor: [Nome e contato]"""
    
    elif tipo_atividade == "solda":
        procedimentos = """PROCEDIMENTOS DE EMERGÊNCIA PARA SOLDAGEM:

1. IMEDIATO (0-2 minutos):
   - Parar imediatamente a soldagem
   - Acionar brigada de emergência interna
   - Ventilar a área para dispersar gases
   - Verificar se há vítimas e tipo de acidente

2. CONTROLE DE INCÊNDIO (2-5 minutos):
   - Usar extintor apropriado para o tipo de fogo
   - Acionar Corpo de Bombeiros (193) se necessário
   - Evacuar área se houver risco de explosão
   - Manter distância segura do local

3. ATENDIMENTO MÉDICO (5-10 minutos):
   - Acionar SAMU (192) para intoxicação por gases
   - Aplicar primeiros socorros para queimaduras
   - Verificar lesões oculares por radiação
   - Monitorar sinais vitais até socorro

4. PÓS-ACIDENTE:
   - Investigação da causa do acidente
   - Verificação de equipamentos de ventilação
   - Revisão dos procedimentos de soldagem
   - Treinamento adicional em segurança

CONTATOS DE EMERGÊNCIA:
- Bombeiros: 193
- SAMU: 192
- Brigada Interna: [Número interno]
- Supervisor: [Nome e contato]"""
    
    elif tipo_atividade == "escavacao":
        procedimentos = """PROCEDIMENTOS DE EMERGÊNCIA PARA ESCAVAÇÃO:

1. IMEDIATO (0-2 minutos):
   - Parar imediatamente a escavação
   - Acionar brigada de emergência interna
   - Verificar se há vítimas soterradas
   - NÃO tentar resgate sem equipamento adequado

2. RESGATE ESPECIALIZADO (2-15 minutos):
   - Acionar Corpo de Bombeiros (193) - especialistas em soterramento
   - Acionar SAMU (192) para atendimento médico
   - Usar equipamentos de escavação seguros
   - Manter comunicação com vítimas se possível

3. ATENDIMENTO MÉDICO (15-30 minutos):
   - Aplicar primeiros socorros para soterramento
   - Verificar lesões por compressão
   - Monitorar sinais vitais constantemente
   - Preparar para transporte hospitalar

4. PÓS-ACIDENTE:
   - Investigação geotécnica do solo
   - Revisão dos procedimentos de escavação
   - Análise de estabilidade dos taludes
   - Treinamento adicional em escavação segura

CONTATOS DE EMERGÊNCIA:
- Bombeiros: 193 (especialistas em soterramento)
- SAMU: 192
- Brigada Interna: [Número interno]
- Supervisor: [Nome e contato]"""
    
    else:
        procedimentos = """PROCEDIMENTOS DE EMERGÊNCIA GERAIS:

1. IMEDIATO (0-2 minutos):
   - Acionar brigada de emergência interna
   - Isolar a área do acidente
   - Verificar se há vítimas
   - Aplicar primeiros socorros básicos

2. ATENDIMENTO MÉDICO (2-10 minutos):
   - Acionar SAMU (192) se necessário
   - Acionar Corpo de Bombeiros (193) se necessário
   - Manter vítima confortável e aquecida
   - Monitorar sinais vitais

3. PÓS-ACIDENTE:
   - Preservar local para investigação
   - Documentar todas as ações
   - Apoiar vítimas e familiares
   - Revisar procedimentos de segurança

CONTATOS DE EMERGÊNCIA:
- Bombeiros: 193
- SAMU: 192
- Brigada Interna: [Número interno]
- Supervisor: [Nome e contato]"""
    
    # Montar APR
    apr_data = {
        "titulo_apr": f"APR - {tarefa}",
        "local": local,
        "data_elaboracao": datetime.now().strftime("%d/%m/%Y"),
        "etapas_e_riscos": etapas,
        "epis_obrigatorios": epis_base,
        "procedimentos_emergencia": procedimentos
    }
    
    return apr_data

def main():
    """Função principal da aplicação"""
    
    # Cabeçalho
    st.markdown('<h1 class="main-header">🛡️ Canteiro Seguro</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Gerador Inteligente de APR com IA - DEMONSTRAÇÃO</p>', unsafe_allow_html=True)
    
    # Aviso de demonstração
    st.info("🎯 **MODO DEMONSTRAÇÃO**: Esta é uma versão simplificada para demonstração. A versão completa inclui integração com Google Cloud AI e processamento paralelo.")
    
    # Tabs principais
    tab1, tab2, tab3 = st.tabs(["🏗️ Gerar APR", "📊 Análise", "ℹ️ Sobre o Sistema"])
    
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
                # Simular processamento
                status_text.text("🔄 Analisando atividade...")
                progress_bar.progress(25)
                
                status_text.text("🔄 Identificando riscos...")
                progress_bar.progress(50)
                
                status_text.text("🔄 Gerando medidas de controle...")
                progress_bar.progress(75)
                
                # Gerar APR
                apr_data = generate_demo_apr(tarefa, local)
                apr_data["data_elaboracao"] = data_elaboracao.strftime("%d/%m/%Y")
                
                status_text.text("📝 Finalizando APR...")
                progress_bar.progress(100)
                
                # Salvar na sessão
                st.session_state.apr_data = apr_data
                
                # Concluir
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
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                # Download do PDF
                try:
                    pdf_generator = APRPDFGenerator()
                    pdf_bytes = pdf_generator.generate_pdf(apr_data)
                    st.download_button(
                        label="📄 Baixar PDF",
                        data=pdf_bytes,
                        file_name=f"apr_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf"
                    )
                except Exception as e:
                    st.error(f"Erro ao gerar PDF: {e}")
            
            with col2:
                # Download do PDF com tabela
                try:
                    pdf_generator = APRPDFGenerator()
                    pdf_bytes = pdf_generator.create_table_pdf(apr_data)
                    st.download_button(
                        label="📊 PDF Tabela",
                        data=pdf_bytes,
                        file_name=f"apr_tabela_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                        mime="application/pdf"
                    )
                except Exception as e:
                    st.error(f"Erro ao gerar PDF tabela: {e}")
            
            with col3:
                # Download do JSON
                json_str = json.dumps(apr_data, indent=2, ensure_ascii=False)
                st.download_button(
                    label="💾 Baixar JSON",
                    data=json_str,
                    file_name=f"apr_demo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
            
            with col4:
                if st.button("🔄 Gerar Nova APR"):
                    st.session_state.apr_data = None
                    st.rerun()
    
    with tab2:
        st.header("📊 Análise do Sistema")
        
        # Estatísticas de demonstração
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Tipo de Análise", "Inteligente")
        
        with col2:
            st.metric("Processamento", "Paralelo")
        
        with col3:
            st.metric("Conformidade", "NRs")
        
        # Funcionalidades do sistema completo
        st.subheader("🚀 Funcionalidades do Sistema Completo")
        
        features = [
            "🤖 **IA Avançada**: Google Vertex AI (Gemini 2.5 Flash)",
            "⚡ **Processamento Paralelo**: Até 4x mais rápido",
            "🔍 **RAG System**: Busca semântica em documentos técnicos",
            "📄 **Geração PDF**: Documentos formatados automaticamente",
            "📊 **Geração Word**: Documentos Word profissionais",
            "☁️ **Google Cloud**: Integração completa com APIs",
            "📈 **Análise Avançada**: Métricas e estatísticas detalhadas",
            "🔧 **Configurável**: Parâmetros ajustáveis",
            "🛡️ **Seguro**: Credenciais locais e processamento seguro"
        ]
        
        for feature in features:
            st.write(feature)
    
    with tab3:
        st.header("ℹ️ Sobre o Sistema")
        
        st.subheader("🎯 Objetivo")
        st.write("O Canteiro Seguro é um sistema inteligente para geração automática de Análise Preliminar de Risco (APR) utilizando Inteligência Artificial e processamento paralelo.")
        
        st.subheader("🏗️ Arquitetura")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Componentes Principais:**")
            st.write("• Interface Streamlit")
            st.write("• Sistema de IA (Google Vertex AI)")
            st.write("• Processamento paralelo")
            st.write("• Sistema RAG")
            st.write("• Geração de documentos")
        
        with col2:
            st.write("**Tecnologias:**")
            st.write("• Python 3.8+")
            st.write("• Streamlit")
            st.write("• Google Cloud AI")
            st.write("• Machine Learning")
            st.write("• Processamento de documentos")
        
        st.subheader("📋 Arquivos do Projeto")
        
        files = [
            "`app.py` - Interface Streamlit completa",
            "`canteiro_seguro_core.py` - Sistema principal com IA",
            "`config.py` - Configurações centralizadas",
            "`requirements.txt` - Dependências Python",
            "`install.bat/.sh` - Scripts de instalação",
            "`run.bat/.sh` - Scripts de execução",
            "`README.md` - Documentação completa",
            "`demo_app.py` - Esta demonstração"
        ]
        
        for file in files:
            st.code(file)
        
        st.subheader("🚀 Como Usar o Sistema Completo")
        
        st.write("1. **Instalar dependências**: Execute `install.bat` (Windows) ou `./install.sh` (Linux/Mac)")
        st.write("2. **Configurar credenciais**: Configure suas credenciais do Google Cloud")
        st.write("3. **Executar sistema**: Execute `run.bat` (Windows) ou `./run.sh` (Linux/Mac)")
        st.write("4. **Acessar interface**: Abra http://localhost:8501 no navegador")
        st.write("5. **Gerar APRs**: Descreva atividades e gere análises automaticamente")
        st.write("6. **Baixar documentos**: PDF formatado ou Word profissional")
        
        st.info("💡 **Esta demonstração inclui geração de PDF! O sistema completo adiciona integração com Google Cloud AI, processamento paralelo e geração automática de documentos Word.**")

if __name__ == "__main__":
    main()

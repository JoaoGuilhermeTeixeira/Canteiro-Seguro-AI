# ======================================================================================
# PROJETO CANTEIRO SEGURO (v4.0) - COM PRÉ-RESUMO PARA EVITAR ESTOURO DE TOKENS
# ======================================================================================

# --------------------------------------------------------------------------------------
# ETAPA 0: INSTALAÇÕES E AUTENTICAÇÃO
# --------------------------------------------------------------------------------------
print("ETAPA 0: Instalando bibliotecas e autenticando...")
!pip install -q --upgrade google-cloud-aiplatform google-cloud-storage pypdf langchain scikit-learn python-docx docxtpl
from google.colab import auth
auth.authenticate_user()
print("✅ Autenticação concluída.")

# --------------------------------------------------------------------------------------
# ETAPA 1: CONFIGURAÇÃO
# --------------------------------------------------------------------------------------
print("\nETAPA 1: Lendo configurações...")
import vertexai
from vertexai.generative_models import GenerativeModel
from vertexai.language_models import TextEmbeddingModel
from google.cloud import storage
from sklearn.metrics.pairwise import cosine_similarity
from docxtpl import DocxTemplate
import docx
import json
import numpy as np
from datetime import datetime
import pypdf
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Configurações do projeto
PROJECT_ID = "arctic-dynamo-467600-k9"
BUCKET_NAME = "documentos-apr-bruno-revisao01"
LOCATION = "us-central1"

# Modelos
MODELO_DE_EMBEDDING = "text-embedding-004"
MODELO_DE_GERACAO = "gemini-2.5-flash"
TOP_K_RAG = 3   # pode ajustar 3-5

# Nomes dos arquivos Word
NOME_DO_TEMPLATE_WORD = "template_apr_gerado.docx"
NOME_DO_ARQUIVO_FINAL = "APR_FINALMENTE_PREENCHIDA.docx"

vertexai.init(project=PROJECT_ID, location=LOCATION)
print(f"✅ Configurado para o projeto '{PROJECT_ID}'.")

# --------------------------------------------------------------------------------------
# ETAPA 2: CRIAÇÃO DO TEMPLATE WORD (Jinja + docxtpl)
# --------------------------------------------------------------------------------------
print(f"\nETAPA 2: Gerando o arquivo de template '{NOME_DO_TEMPLATE_WORD}'...")
try:
    doc = docx.Document()
    doc.add_heading('ANÁLISE PRELIMINAR DE RISCO (APR)', level=1)

    p = doc.add_paragraph()
    p.add_run('Título: ').bold = True
    doc.add_paragraph('{{ titulo_apr }}')

    p = doc.add_paragraph()
    p.add_run('Local: ').bold = True
    doc.add_paragraph('{{ local }}')

    p = doc.add_paragraph()
    p.add_run('Data: ').bold = True
    doc.add_paragraph('{{ data_elaboracao }}')

    doc.add_heading('ETAPAS DA TAREFA, RISCOS E MEDIDAS DE CONTROLE', level=3)
    table = doc.add_table(rows=2, cols=5)
    table.style = 'Table Grid'
    hdr = table.rows[0].cells
    hdr[0].text = 'Etapa da Tarefa'
    hdr[1].text = 'Perigos Identificados'
    hdr[2].text = 'Riscos Associados'
    hdr[3].text = 'Medidas de Controle Recomendadas'
    hdr[4].text = 'Classificação do Risco Residual'

    row = table.rows[1].cells
    row[0].text = '{% for r in etapas_e_riscos %}{{ r.etapa_tarefa }}{% if not loop.last %}\n---\n{% endif %}{% endfor %}'
    row[1].text = '{% for r in etapas_e_riscos %}{{ r.perigos_identificados|join("\\n- ") }}{% if not loop.last %}\n---\n{% endif %}{% endfor %}'
    row[2].text = '{% for r in etapas_e_riscos %}{{ r.riscos_associados|join("\\n- ") }}{% if not loop.last %}\n---\n{% endif %}{% endfor %}'
    row[3].text = '{% for r in etapas_e_riscos %}{{ r.medidas_de_controle_recomendadas|join("\\n- ") }}{% if not loop.last %}\n---\n{% endif %}{% endfor %}'
    row[4].text = '{% for r in etapas_e_riscos %}{{ r.classificacao_risco_residual }}{% if not loop.last %}\n---\n{% endif %}{% endfor %}'

    doc.add_heading('EQUIPAMENTOS DE PROTEÇÃO INDIVIDUAL (EPIs) OBRIGATÓRIOS', level=3)
    doc.add_paragraph('{{ epis_obrigatorios|join("\\n- ") }}')

    doc.add_heading('PROCEDIMENTOS DE EMERGÊNCIA', level=3)
    doc.add_paragraph('{{ procedimentos_emergencia }}')

    doc.save(NOME_DO_TEMPLATE_WORD)
    print(f"✅ Template '{NOME_DO_TEMPLATE_WORD}' criado com sucesso.")
except Exception as e:
    print(f"❌ ERRO ao criar o template: {e}")

# --------------------------------------------------------------------------------------
# ETAPA 3: INPUT DO USUÁRIO + RAG + CONTROLE DE TOKENS + IA + WORD PADRÃO OURO
# --------------------------------------------------------------------------------------

from docx.shared import Pt
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

response = None
try:
    print("\nETAPA 3: Iniciando a análise de IA...")

    # 1) Input do usuário
    TAREFA_DO_USUARIO = input("Digite a atividade/serviço para gerar APR: ")

    # 2) Carregar PDFs do bucket
    storage_client = storage.Client(project=PROJECT_ID)
    bucket = storage_client.bucket(BUCKET_NAME)
    all_chunks = []

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    MAX_CHARS = 4000

    print("-> Lendo e processando PDFs do bucket...")
    for blob in bucket.list_blobs():
        if blob.name.lower().endswith(".pdf"):
            try:
                with blob.open("rb") as pdf_file:
                    pdf_reader = pypdf.PdfReader(pdf_file)
                    pdf_text = "".join(page.extract_text() or "" for page in pdf_reader.pages)
                    if not pdf_text.strip():
                        print(f"[WARN] PDF sem texto (talvez OCR necessário): {blob.name}")
                        continue

                    chunks = text_splitter.split_text(pdf_text)
                    safe_chunks = [c[:MAX_CHARS] if len(c) > MAX_CHARS else c for c in chunks]
                    for chunk in safe_chunks:
                        all_chunks.append({"source": blob.name, "content": chunk})
            except Exception as e:
                print(f"[WARN] Erro ao processar {blob.name}: {e}")
                continue

    if not all_chunks:
        raise RuntimeError("Nenhum texto carregado dos PDFs. Verifique o bucket ou faça OCR.")

    lengths = [len(c['content']) for c in all_chunks]
    print(f"Total de chunks: {len(all_chunks)} | Média: {int(np.mean(lengths))} | Máx: {max(lengths)}")

    # 3) Embeddings simplificado em lotes
    print("-> Vetorizando conteúdo...")
    embedding_model = TextEmbeddingModel.from_pretrained(MODELO_DE_EMBEDDING)
    vectors, batch_texts, current_size = [], [], 0
    MAX_BATCH_CHARS = 15000

    for chunk in all_chunks:
        text = chunk["content"]
        if current_size + len(text) > MAX_BATCH_CHARS and batch_texts:
            res = embedding_model.get_embeddings(batch_texts)
            vectors.extend([e.values for e in res])
            batch_texts, current_size = [], 0
        batch_texts.append(text)
        current_size += len(text)

    if batch_texts:
        res = embedding_model.get_embeddings(batch_texts)
        vectors.extend([e.values for e in res])

    embeddings_array = np.array(vectors)
    print(f"✅ Embeddings concluídos: {len(vectors)} vetores gerados")

    # 4) Similaridade RAG
    print("-> Buscando contexto relevante (RAG)...")
    query_embedding = embedding_model.get_embeddings([TAREFA_DO_USUARIO])[0].values
    similarities = cosine_similarity([query_embedding], embeddings_array)[0]

    TOP_K_RAG = 3
    top_indices = similarities.argsort()[-TOP_K_RAG:][::-1]
    selecionados = [all_chunks[i]['content'] for i in top_indices]

    # 5) Resumir chunks
    print("-> Resumindo contexto...")
    gen = GenerativeModel(MODELO_DE_GERACAO)
    resumos = []
    for ch in selecionados:
        resumo_prompt = f"Resuma tecnicamente este trecho em até 80 palavras, preservando riscos, medidas e citações de NRs:\n\n{ch[:2000]}"
        resumo_resp = gen.generate_content(resumo_prompt)
        resumos.append(resumo_resp.text.strip()[:500])

    contexto_recuperado = "\n---\n".join(resumos)
    if len(contexto_recuperado) > 3000:
        contexto_recuperado = contexto_recuperado[:3000] + "... [texto truncado]"

    # 6) Prompt final refinado
    data_str = datetime.now().strftime("%d/%m/%Y")
    json_exemplo = '''{
  "titulo_apr": "APR - ATIVIDADE",
  "local": "Local",
  "data_elaboracao": "DATA",
  "etapas_e_riscos": [
    {
      "etapa_tarefa": "Etapa",
      "perigos_identificados": ["Perigo1"],
      "riscos_associados": ["Risco1"],
      "medidas_de_controle_recomendadas": ["Medida1 - NR XX"],
      "classificacao_risco_residual": "Baixo/Médio/Alto"
    }
  ],
  "epis_obrigatorios": ["EPI1"],
  "procedimentos_emergencia": "Procedimento"
}'''

    prompt_final = f"""
# PERSONA
Você é um Engenheiro de Segurança do Trabalho Sênior, especialista nas NRs e em análise de riscos.

# CONTEXTO (resumos de normas)
{contexto_recuperado}

# ATIVIDADE
{TAREFA_DO_USUARIO}

# TAREFA
Preencha a APR em JSON no formato abaixo, respeitando as regras:

{json_exemplo}

# REGRAS
- Preencha TODOS os campos do JSON.
- "epis_obrigatorios" nunca pode ficar vazio.
  * Se a atividade envolver altura → inclua capacete com jugular, cinto paraquedista com talabarte duplo, botas, luvas, óculos.
  * Se envolver espaço confinado → inclua detector de gases, máscara com filtro, cinturão.
  * Se envolver inflamáveis → inclua EPI antichamas.
- "procedimentos_emergencia" nunca pode ficar vazio.
  * Se não houver no contexto, inclua: acionar brigada, primeiros socorros, evacuação, bombeiros (193).
- "classificacao_risco_residual":
  * Altura, espaço confinado, escavação profunda ou inflamáveis → "Alto".
  * Máquinas em operação ou eletricidade → "Médio" ou "Alto".
  * Só use "Baixo" se atividade for administrativa.
- Cite sempre a NR correspondente nas medidas de controle.
- Responda SOMENTE com JSON válido.
"""

    print("-> Chamando Gemini...")
    response = gen.generate_content(prompt_final)
    if not response.text:
        raise ValueError("Resposta vazia da IA")

    # 7) Extrair JSON
    txt = response.text.strip()
    start, end = txt.find('{'), txt.rfind('}') + 1
    dados_da_apr = json.loads(txt[start:end])

    # 8) Pós-processamento inteligente
    atividade = TAREFA_DO_USUARIO.lower()

    if not dados_da_apr.get("epis_obrigatorios"):
        dados_da_apr["epis_obrigatorios"] = ["Capacete", "Botas", "Luvas", "Óculos"]

    if "altura" in atividade or "andaime" in atividade:
        dados_da_apr["epis_obrigatorios"].append("Cinto de segurança tipo paraquedista com talabarte duplo")
        for etapa in dados_da_apr.get("etapas_e_riscos", []):
            etapa["classificacao_risco_residual"] = "Alto"

    if "confinado" in atividade or "espaço confinado" in atividade:
        dados_da_apr["epis_obrigatorios"] += ["Detector de gases", "Máscara com filtro", "Cinturão de segurança"]
        for etapa in dados_da_apr.get("etapas_e_riscos", []):
            etapa["classificacao_risco_residual"] = "Alto"

    if "inflamável" in atividade or "combustível" in atividade:
        dados_da_apr["epis_obrigatorios"] += ["Avental antichamas", "Luvas resistentes a químicos"]
        for etapa in dados_da_apr.get("etapas_e_riscos", []):
            etapa["classificacao_risco_residual"] = "Alto"

    if not dados_da_apr.get("procedimentos_emergencia"):
        dados_da_apr["procedimentos_emergencia"] = (
            "Acionar brigada de emergência, aplicar primeiros socorros, evacuar a área e acionar o Corpo de Bombeiros (193)."
        )

    # 9) Gerar documento Word com formatação top
    print(f"-> Gerando Word '{NOME_DO_ARQUIVO_FINAL}'...")
    doc = docx.Document()

    # Título centralizado
    title = doc.add_heading('ANÁLISE PRELIMINAR DE RISCO (APR)', level=1)
    title.alignment = 1

    p = doc.add_paragraph(); p.add_run('Título: ').bold = True
    doc.add_paragraph(dados_da_apr.get("titulo_apr", "N/A"))

    p = doc.add_paragraph(); p.add_run('Local: ').bold = True
    doc.add_paragraph(dados_da_apr.get("local", "N/A"))

    p = doc.add_paragraph(); p.add_run('Data: ').bold = True
    doc.add_paragraph(dados_da_apr.get("data_elaboracao", data_str))

    # Tabela formatada
    doc.add_heading('ETAPAS DA TAREFA, RISCOS E MEDIDAS DE CONTROLE', level=2)
    table = doc.add_table(rows=1, cols=5)
    table.style = 'Table Grid'
    headers = [
        "Etapa da Tarefa", "Perigos Identificados", "Riscos Associados",
        "Medidas de Controle Recomendadas", "Classificação do Risco Residual"
    ]
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = h
        for run in hdr[i].paragraphs[0].runs:
            run.bold = True
        hdr[i].paragraphs[0].alignment = 1
        shading = parse_xml(r'<w:shd {} w:fill="D9D9D9"/>'.format(nsdecls('w')))
        hdr[i]._tc.get_or_add_tcPr().append(shading)

    for etapa in dados_da_apr.get("etapas_e_riscos", []):
        row = table.add_row().cells
        row[0].text = etapa.get("etapa_tarefa", "N/A")
        row[1].text = "\n".join(etapa.get("perigos_identificados", []))
        row[2].text = "\n".join(etapa.get("riscos_associados", []))
        row[3].text = "\n".join(etapa.get("medidas_de_controle_recomendadas", []))
        row[4].text = etapa.get("classificacao_risco_residual", "N/A")
        for cell in row:
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after = Pt(6)
                paragraph.alignment = 0

    # EPIs
    doc.add_heading('EQUIPAMENTOS DE PROTEÇÃO INDIVIDUAL (EPIs) OBRIGATÓRIOS', level=2)
    for epi in dados_da_apr.get("epis_obrigatorios", []):
        doc.add_paragraph(f"- {epi}", style="List Bullet")

    # Procedimentos
    doc.add_heading('PROCEDIMENTOS DE EMERGÊNCIA', level=2)
    doc.add_paragraph(dados_da_apr.get("procedimentos_emergencia", "N/A"))

    doc.save(NOME_DO_ARQUIVO_FINAL)
    print(f"\n🎉 SUCESSO! Arquivo Word '{NOME_DO_ARQUIVO_FINAL}' gerado com formatação padrão ouro!")

except Exception as e:
    print(f"\n❌ ERRO: O processo foi interrompido na ETAPA 3.")
    print(f"Detalhe do erro: {e}")
    if response and hasattr(response, "text"):
        print("\n--- RESPOSTA BRUTA DA IA ---")
        print(response.text[:1000])
        print("------------------------------------------")


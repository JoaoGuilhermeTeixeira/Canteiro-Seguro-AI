"""
Canteiro Seguro - Core do Sistema
Sistema de geração de APR (Análise Preliminar de Risco) com IA
"""
import os
import json
import io
import numpy as np
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict, Any, Tuple
import logging

# Google Cloud imports
import vertexai
from vertexai.generative_models import GenerativeModel
from vertexai.language_models import TextEmbeddingModel
from google.cloud import storage

# Processamento de documentos
import pypdf
from langchain.text_splitter import RecursiveCharacterTextSplitter
from sklearn.metrics.pairwise import cosine_similarity

# Processamento de Word
import docx
from docx.shared import Pt
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

# Configurações
from config import *

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CanteiroSeguroCore:
    """Classe principal do sistema Canteiro Seguro"""
    
    def __init__(self):
        """Inicializa o sistema"""
        self.storage_client = None
        self.bucket = None
        self.embedding_model = None
        self.generation_model = None
        self.all_chunks = []
        self.embeddings_array = None
        
    def initialize_google_cloud(self, credentials_path: str = None):
        """Inicializa os serviços do Google Cloud"""
        try:
            if credentials_path:
                os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path
            
            # Inicializar Vertex AI
            vertexai.init(project=PROJECT_ID, location=LOCATION)
            
            # Inicializar Storage
            self.storage_client = storage.Client(project=PROJECT_ID)
            self.bucket = self.storage_client.bucket(BUCKET_NAME)
            
            # Inicializar modelos
            self.embedding_model = TextEmbeddingModel.from_pretrained(MODELO_DE_EMBEDDING)
            self.generation_model = GenerativeModel(MODELO_DE_GERACAO)
            
            logger.info("✅ Google Cloud inicializado com sucesso")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erro ao inicializar Google Cloud: {e}")
            return False
    
    def process_pdf_chunk(self, blob_info: Tuple[str, bytes]) -> List[Dict[str, str]]:
        """Processa um PDF em chunks (para processamento paralelo)"""
        blob_name, pdf_content = blob_info
        chunks = []
        
        try:
            pdf_reader = pypdf.PdfReader(io.BytesIO(pdf_content))
            pdf_text = "".join(page.extract_text() or "" for page in pdf_reader.pages)
            
            if not pdf_text.strip():
                logger.warning(f"[WARN] PDF sem texto: {blob_name}")
                return chunks
            
            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=CHUNK_SIZE, 
                chunk_overlap=CHUNK_OVERLAP
            )
            
            pdf_chunks = text_splitter.split_text(pdf_text)
            safe_chunks = [
                c[:MAX_CHARS] if len(c) > MAX_CHARS else c 
                for c in pdf_chunks
            ]
            
            for chunk in safe_chunks:
                chunks.append({"source": blob_name, "content": chunk})
                
        except Exception as e:
            logger.error(f"Erro ao processar {blob_name}: {e}")
            
        return chunks
    
    def load_documents_parallel(self) -> bool:
        """Carrega documentos do bucket em paralelo"""
        try:
            logger.info("Carregando documentos do bucket...")
            
            # Coletar todos os PDFs
            pdf_blobs = []
            for blob in self.bucket.list_blobs():
                if blob.name.lower().endswith(".pdf"):
                    try:
                        pdf_content = blob.download_as_bytes()
                        pdf_blobs.append((blob.name, pdf_content))
                    except Exception as e:
                        logger.warning(f"Erro ao baixar {blob.name}: {e}")
            
            if not pdf_blobs:
                logger.error("Nenhum PDF encontrado no bucket")
                return False
            
            # Processar PDFs em paralelo
            all_chunks = []
            with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
                future_to_blob = {
                    executor.submit(self.process_pdf_chunk, blob_info): blob_info[0] 
                    for blob_info in pdf_blobs
                }
                
                for future in as_completed(future_to_blob):
                    blob_name = future_to_blob[future]
                    try:
                        chunks = future.result()
                        all_chunks.extend(chunks)
                        logger.info(f"Processado {blob_name}: {len(chunks)} chunks")
                    except Exception as e:
                        logger.error(f"Erro ao processar {blob_name}: {e}")
            
            self.all_chunks = all_chunks
            
            if not self.all_chunks:
                logger.error("Nenhum texto carregado dos PDFs")
                return False
            
            lengths = [len(c['content']) for c in self.all_chunks]
            logger.info(f"Total de chunks: {len(self.all_chunks)} | Média: {int(np.mean(lengths))} | Máx: {max(lengths)}")
            
            return True
            
        except Exception as e:
            logger.error(f"Erro ao carregar documentos: {e}")
            return False
    
    def generate_embeddings_parallel(self) -> bool:
        """Gera embeddings em paralelo"""
        try:
            logger.info("Gerando embeddings...")
            
            # Preparar textos para processamento em lotes
            texts = [chunk["content"] for chunk in self.all_chunks]
            
            # Processar em lotes paralelos
            batch_size = max(1, len(texts) // MAX_WORKERS)
            text_batches = [texts[i:i + batch_size] for i in range(0, len(texts), batch_size)]
            
            all_embeddings = []
            
            with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
                future_to_batch = {
                    executor.submit(self._process_embedding_batch, batch): i 
                    for i, batch in enumerate(text_batches)
                }
                
                for future in as_completed(future_to_batch):
                    batch_idx = future_to_batch[future]
                    try:
                        embeddings = future.result()
                        all_embeddings.extend(embeddings)
                        logger.info(f"Processado lote {batch_idx + 1}/{len(text_batches)}")
                    except Exception as e:
                        logger.error(f"Erro no lote {batch_idx}: {e}")
            
            self.embeddings_array = np.array(all_embeddings)
            logger.info(f"✅ Embeddings concluídos: {len(all_embeddings)} vetores")
            
            return True
            
        except Exception as e:
            logger.error(f"Erro ao gerar embeddings: {e}")
            return False
    
    def _process_embedding_batch(self, text_batch: List[str]) -> List[List[float]]:
        """Processa um lote de embeddings"""
        try:
            # Processar em sub-lotes para respeitar limites
            embeddings = []
            current_batch = []
            current_size = 0
            
            for text in text_batch:
                if current_size + len(text) > MAX_BATCH_CHARS and current_batch:
                    res = self.embedding_model.get_embeddings(current_batch)
                    embeddings.extend([e.values for e in res])
                    current_batch, current_size = [], 0
                
                current_batch.append(text)
                current_size += len(text)
            
            if current_batch:
                res = self.embedding_model.get_embeddings(current_batch)
                embeddings.extend([e.values for e in res])
            
            return embeddings
            
        except Exception as e:
            logger.error(f"Erro no processamento de lote: {e}")
            return []
    
    def retrieve_relevant_context(self, query: str) -> str:
        """Recupera contexto relevante usando RAG"""
        try:
            logger.info("Buscando contexto relevante...")
            
            # Gerar embedding da query
            query_embedding = self.embedding_model.get_embeddings([query])[0].values
            
            # Calcular similaridades
            similarities = cosine_similarity([query_embedding], self.embeddings_array)[0]
            
            # Selecionar top K
            top_indices = similarities.argsort()[-TOP_K_RAG:][::-1]
            selected_chunks = [self.all_chunks[i]['content'] for i in top_indices]
            
            # Resumir chunks em paralelo
            resumos = self._summarize_chunks_parallel(selected_chunks)
            
            contexto_recuperado = "\n---\n".join(resumos)
            if len(contexto_recuperado) > 3000:
                contexto_recuperado = contexto_recuperado[:3000] + "... [texto truncado]"
            
            return contexto_recuperado
            
        except Exception as e:
            logger.error(f"Erro ao recuperar contexto: {e}")
            return ""
    
    def _summarize_chunks_parallel(self, chunks: List[str]) -> List[str]:
        """Resume chunks em paralelo"""
        try:
            resumos = []
            
            with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
                future_to_chunk = {
                    executor.submit(self._summarize_single_chunk, chunk): i 
                    for i, chunk in enumerate(chunks)
                }
                
                # Manter ordem dos resumos
                chunk_resumos = [None] * len(chunks)
                
                for future in as_completed(future_to_chunk):
                    chunk_idx = future_to_chunk[future]
                    try:
                        resumo = future.result()
                        chunk_resumos[chunk_idx] = resumo
                    except Exception as e:
                        logger.error(f"Erro ao resumir chunk {chunk_idx}: {e}")
                        chunk_resumos[chunk_idx] = chunks[chunk_idx][:500]  # Fallback
                
                resumos = [r for r in chunk_resumos if r is not None]
            
            return resumos
            
        except Exception as e:
            logger.error(f"Erro ao resumir chunks: {e}")
            return chunks[:3]  # Fallback
    
    def _summarize_single_chunk(self, chunk: str) -> str:
        """Resume um único chunk"""
        try:
            resumo_prompt = f"Resuma tecnicamente este trecho em até 80 palavras, preservando riscos, medidas e citações de NRs:\n\n{chunk[:2000]}"
            resumo_resp = self.generation_model.generate_content(resumo_prompt)
            return resumo_resp.text.strip()[:500]
        except Exception as e:
            logger.error(f"Erro ao resumir chunk: {e}")
            return chunk[:500]
    
    def generate_apr(self, tarefa_usuario: str, local: str = "Local não especificado") -> Dict[str, Any]:
        """Gera a APR completa"""
        try:
            logger.info(f"Gerando APR para: {tarefa_usuario}")
            
            # Recuperar contexto
            contexto_recuperado = self.retrieve_relevant_context(tarefa_usuario)
            
            # Preparar prompt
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
{tarefa_usuario}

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

            # Gerar resposta
            response = self.generation_model.generate_content(prompt_final)
            if not response.text:
                raise ValueError("Resposta vazia da IA")
            
            # Extrair JSON
            txt = response.text.strip()
            start, end = txt.find('{'), txt.rfind('}') + 1
            dados_da_apr = json.loads(txt[start:end])
            
            # Pós-processamento
            dados_da_apr = self._post_process_apr(dados_da_apr, tarefa_usuario, local, data_str)
            
            return dados_da_apr
            
        except Exception as e:
            logger.error(f"Erro ao gerar APR: {e}")
            raise
    
    def _post_process_apr(self, dados_da_apr: Dict[str, Any], tarefa: str, local: str, data: str) -> Dict[str, Any]:
        """Aplica pós-processamento inteligente na APR"""
        # Atualizar campos básicos
        dados_da_apr["local"] = local
        dados_da_apr["data_elaboracao"] = data
        if not dados_da_apr.get("titulo_apr"):
            dados_da_apr["titulo_apr"] = f"APR - {tarefa}"
        
        # Garantir EPIs obrigatórios
        if not dados_da_apr.get("epis_obrigatorios"):
            dados_da_apr["epis_obrigatorios"] = ["Capacete", "Botas", "Luvas", "Óculos"]
        
        atividade = tarefa.lower()
        
        # EPIs específicos por tipo de atividade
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
        
        # Procedimentos de emergência padrão
        if not dados_da_apr.get("procedimentos_emergencia"):
            dados_da_apr["procedimentos_emergencia"] = (
                "Acionar brigada de emergência, aplicar primeiros socorros, evacuar a área e acionar o Corpo de Bombeiros (193)."
            )
        
        return dados_da_apr
    
    def generate_word_document(self, dados_apr: Dict[str, Any], output_path: str = None) -> str:
        """Gera documento Word formatado"""
        try:
            if not output_path:
                output_path = NOME_DO_ARQUIVO_FINAL
            
            logger.info(f"Gerando documento Word: {output_path}")
            
            doc = docx.Document()
            
            # Título centralizado
            title = doc.add_heading('ANÁLISE PRELIMINAR DE RISCO (APR)', level=1)
            title.alignment = 1
            
            # Informações básicas
            p = doc.add_paragraph()
            p.add_run('Título: ').bold = True
            doc.add_paragraph(dados_apr.get("titulo_apr", "N/A"))
            
            p = doc.add_paragraph()
            p.add_run('Local: ').bold = True
            doc.add_paragraph(dados_apr.get("local", "N/A"))
            
            p = doc.add_paragraph()
            p.add_run('Data: ').bold = True
            doc.add_paragraph(dados_apr.get("data_elaboracao", "N/A"))
            
            # Tabela de riscos
            doc.add_heading('ETAPAS DA TAREFA, RISCOS E MEDIDAS DE CONTROLE', level=2)
            table = doc.add_table(rows=1, cols=5)
            table.style = 'Table Grid'
            
            headers = [
                "Etapa da Tarefa", "Perigos Identificados", "Riscos Associados",
                "Medidas de Controle Recomendadas", "Classificação do Risco Residual"
            ]
            
            # Cabeçalho formatado
            hdr = table.rows[0].cells
            for i, h in enumerate(headers):
                hdr[i].text = h
                for run in hdr[i].paragraphs[0].runs:
                    run.bold = True
                hdr[i].paragraphs[0].alignment = 1
                shading = parse_xml(r'<w:shd {} w:fill="D9D9D9"/>'.format(nsdecls('w')))
                hdr[i]._tc.get_or_add_tcPr().append(shading)
            
            # Dados da tabela
            for etapa in dados_apr.get("etapas_e_riscos", []):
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
            for epi in dados_apr.get("epis_obrigatorios", []):
                doc.add_paragraph(f"- {epi}", style="List Bullet")
            
            # Procedimentos
            doc.add_heading('PROCEDIMENTOS DE EMERGÊNCIA', level=2)
            doc.add_paragraph(dados_apr.get("procedimentos_emergencia", "N/A"))
            
            # Salvar documento
            doc.save(output_path)
            logger.info(f"✅ Documento Word gerado: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"Erro ao gerar documento Word: {e}")
            raise

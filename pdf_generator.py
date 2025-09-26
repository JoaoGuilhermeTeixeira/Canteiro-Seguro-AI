"""
Gerador de PDF para APR (Análise Preliminar de Risco)
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import io
from datetime import datetime
from typing import Dict, Any

class APRPDFGenerator:
    """Gerador de PDF para APR"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Configura estilos personalizados"""
        # Título principal
        self.styles.add(ParagraphStyle(
            name='TituloPrincipal',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=20,
            alignment=TA_CENTER,
            textColor=HexColor('#1f77b4'),
            fontName='Helvetica-Bold'
        ))
        
        # Subtítulo
        self.styles.add(ParagraphStyle(
            name='Subtitulo',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            spaceBefore=12,
            textColor=HexColor('#2c3e50'),
            fontName='Helvetica-Bold'
        ))
        
        # Texto normal
        self.styles.add(ParagraphStyle(
            name='TextoNormal',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            alignment=TA_JUSTIFY,
            fontName='Helvetica'
        ))
        
        # Texto em negrito
        self.styles.add(ParagraphStyle(
            name='TextoNegrito',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        ))
        
        # Cabeçalho da tabela
        self.styles.add(ParagraphStyle(
            name='CabecalhoTabela',
            parent=self.styles['Normal'],
            fontSize=9,
            fontName='Helvetica-Bold',
            alignment=TA_CENTER,
            textColor=white
        ))
        
        # Célula da tabela
        self.styles.add(ParagraphStyle(
            name='CelulaTabela',
            parent=self.styles['Normal'],
            fontSize=8,
            fontName='Helvetica',
            alignment=TA_LEFT
        ))
    
    def create_header(self, canvas, doc):
        """Cria cabeçalho da página"""
        canvas.saveState()
        canvas.setFont('Helvetica-Bold', 16)
        canvas.setFillColor(HexColor('#1f77b4'))
        canvas.drawString(50, A4[1] - 50, "CANTEIRO SEGURO")
        canvas.setFont('Helvetica', 10)
        canvas.setFillColor(black)
        canvas.drawString(50, A4[1] - 70, "Sistema de Geração de APR com IA")
        canvas.restoreState()
    
    def create_footer(self, canvas, doc):
        """Cria rodapé da página"""
        canvas.saveState()
        canvas.setFont('Helvetica', 8)
        canvas.setFillColor(HexColor('#666666'))
        canvas.drawString(50, 50, f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        canvas.drawRightString(A4[0] - 50, 50, f"Página {doc.page}")
        canvas.restoreState()
    
    def generate_pdf(self, apr_data: Dict[str, Any]) -> bytes:
        """Gera PDF da APR"""
        buffer = io.BytesIO()
        
        # Criar documento
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=50,
            leftMargin=50,
            topMargin=100,
            bottomMargin=100
        )
        
        # Elementos do documento
        story = []
        
        # Título principal
        story.append(Paragraph("ANÁLISE PRELIMINAR DE RISCO (APR)", self.styles['TituloPrincipal']))
        story.append(Spacer(1, 20))
        
        # Informações básicas
        story.append(Paragraph("INFORMAÇÕES BÁSICAS", self.styles['Subtitulo']))
        
        info_data = [
            ['Título:', apr_data.get('titulo_apr', 'N/A')],
            ['Local:', apr_data.get('local', 'N/A')],
            ['Data de Elaboração:', apr_data.get('data_elaboracao', 'N/A')]
        ]
        
        info_table = Table(info_data, colWidths=[4*cm, 12*cm])
        info_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(info_table)
        story.append(Spacer(1, 20))
        
        # Etapas e riscos
        story.append(Paragraph("ETAPAS DA TAREFA, RISCOS E MEDIDAS DE CONTROLE", self.styles['Subtitulo']))
        story.append(Spacer(1, 10))
        
        etapas = apr_data.get('etapas_e_riscos', [])
        if etapas:
            for i, etapa in enumerate(etapas, 1):
                # Título da etapa
                story.append(Paragraph(f"Etapa {i}: {etapa.get('etapa_tarefa', 'N/A')}", self.styles['TextoNegrito']))
                story.append(Spacer(1, 5))
                
                # Perigos identificados
                story.append(Paragraph("Perigos Identificados:", self.styles['TextoNegrito']))
                perigos = etapa.get('perigos_identificados', [])
                for perigo in perigos:
                    story.append(Paragraph(f"• {perigo}", self.styles['TextoNormal']))
                story.append(Spacer(1, 5))
                
                # Riscos associados
                story.append(Paragraph("Riscos Associados:", self.styles['TextoNegrito']))
                riscos = etapa.get('riscos_associados', [])
                for risco in riscos:
                    story.append(Paragraph(f"• {risco}", self.styles['TextoNormal']))
                story.append(Spacer(1, 5))
                
                # Medidas de controle
                story.append(Paragraph("Medidas de Controle Recomendadas:", self.styles['TextoNegrito']))
                medidas = etapa.get('medidas_de_controle_recomendadas', [])
                for medida in medidas:
                    story.append(Paragraph(f"• {medida}", self.styles['TextoNormal']))
                story.append(Spacer(1, 5))
                
                # Classificação do risco
                classificacao = etapa.get('classificacao_risco_residual', 'N/A')
                cor_risco = self.get_risk_color(classificacao)
                story.append(Paragraph(f"Classificação do Risco Residual: {classificacao}", 
                                     self.styles['TextoNegrito']))
                story.append(Spacer(1, 15))
        else:
            story.append(Paragraph("Nenhuma etapa de risco identificada.", self.styles['TextoNormal']))
        
        # EPIs
        story.append(Paragraph("EQUIPAMENTOS DE PROTEÇÃO INDIVIDUAL (EPIs) OBRIGATÓRIOS", self.styles['Subtitulo']))
        story.append(Spacer(1, 10))
        
        epis = apr_data.get('epis_obrigatorios', [])
        if epis:
            for epi in epis:
                story.append(Paragraph(f"• {epi}", self.styles['TextoNormal']))
        else:
            story.append(Paragraph("Nenhum EPI especificado.", self.styles['TextoNormal']))
        
        story.append(Spacer(1, 20))
        
        # Procedimentos de emergência
        story.append(Paragraph("PROCEDIMENTOS DE EMERGÊNCIA", self.styles['Subtitulo']))
        story.append(Spacer(1, 10))
        
        procedimentos = apr_data.get('procedimentos_emergencia', 'N/A')
        story.append(Paragraph(procedimentos, self.styles['TextoNormal']))
        
        # Construir PDF
        doc.build(story, onFirstPage=self.create_header, onLaterPages=self.create_header)
        
        # Retornar bytes
        buffer.seek(0)
        return buffer.getvalue()
    
    def get_risk_color(self, classificacao: str) -> str:
        """Retorna cor baseada na classificação de risco"""
        if classificacao.lower() == 'alto':
            return '#dc3545'  # Vermelho
        elif classificacao.lower() == 'médio':
            return '#ffc107'  # Amarelo
        else:
            return '#28a745'  # Verde
    
    def create_table_pdf(self, apr_data: Dict[str, Any]) -> bytes:
        """Cria PDF com tabela formatada"""
        buffer = io.BytesIO()
        
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=30,
            leftMargin=30,
            topMargin=100,
            bottomMargin=100
        )
        
        story = []
        
        # Título
        story.append(Paragraph("ANÁLISE PRELIMINAR DE RISCO (APR)", self.styles['TituloPrincipal']))
        story.append(Spacer(1, 20))
        
        # Informações básicas
        story.append(Paragraph("INFORMAÇÕES BÁSICAS", self.styles['Subtitulo']))
        
        info_data = [
            ['Título:', apr_data.get('titulo_apr', 'N/A')],
            ['Local:', apr_data.get('local', 'N/A')],
            ['Data:', apr_data.get('data_elaboracao', 'N/A')]
        ]
        
        info_table = Table(info_data, colWidths=[3*cm, 13*cm])
        info_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(info_table)
        story.append(Spacer(1, 20))
        
        # Tabela de riscos
        story.append(Paragraph("ETAPAS, RISCOS E MEDIDAS DE CONTROLE", self.styles['Subtitulo']))
        story.append(Spacer(1, 10))
        
        etapas = apr_data.get('etapas_e_riscos', [])
        if etapas:
            # Cabeçalho da tabela
            header_data = [
                'Etapa da Tarefa',
                'Perigos Identificados', 
                'Riscos Associados',
                'Medidas de Controle',
                'Classificação'
            ]
            
            # Dados da tabela
            table_data = [header_data]
            
            for etapa in etapas:
                perigos = '\n'.join([f"• {p}" for p in etapa.get('perigos_identificados', [])])
                riscos = '\n'.join([f"• {r}" for r in etapa.get('riscos_associados', [])])
                medidas = '\n'.join([f"• {m}" for m in etapa.get('medidas_de_controle_recomendadas', [])])
                
                table_data.append([
                    etapa.get('etapa_tarefa', 'N/A'),
                    perigos,
                    riscos,
                    medidas,
                    etapa.get('classificacao_risco_residual', 'N/A')
                ])
            
            # Criar tabela
            risk_table = Table(table_data, colWidths=[3*cm, 3*cm, 3*cm, 3*cm, 2*cm])
            risk_table.setStyle(TableStyle([
                # Cabeçalho
                ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1f77b4')),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 8),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                
                # Células
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 7),
                ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 1), (-1, -1), 'TOP'),
                
                # Bordas
                ('GRID', (0, 0), (-1, -1), 1, black),
                ('LEFTPADDING', (0, 0), (-1, -1), 4),
                ('RIGHTPADDING', (0, 0), (-1, -1), 4),
                ('TOPPADDING', (0, 0), (-1, -1), 4),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
                
                # Cores de risco
                ('TEXTCOLOR', (4, 1), (4, -1), self.get_risk_color(table_data[1][4]) if len(table_data) > 1 else black),
            ]))
            
            story.append(risk_table)
        else:
            story.append(Paragraph("Nenhuma etapa de risco identificada.", self.styles['TextoNormal']))
        
        story.append(Spacer(1, 20))
        
        # EPIs
        story.append(Paragraph("EQUIPAMENTOS DE PROTEÇÃO INDIVIDUAL (EPIs)", self.styles['Subtitulo']))
        story.append(Spacer(1, 10))
        
        epis = apr_data.get('epis_obrigatorios', [])
        if epis:
            for epi in epis:
                story.append(Paragraph(f"• {epi}", self.styles['TextoNormal']))
        else:
            story.append(Paragraph("Nenhum EPI especificado.", self.styles['TextoNormal']))
        
        story.append(Spacer(1, 20))
        
        # Procedimentos
        story.append(Paragraph("PROCEDIMENTOS DE EMERGÊNCIA", self.styles['Subtitulo']))
        story.append(Spacer(1, 10))
        
        procedimentos = apr_data.get('procedimentos_emergencia', 'N/A')
        story.append(Paragraph(procedimentos, self.styles['TextoNormal']))
        
        # Construir PDF
        doc.build(story, onFirstPage=self.create_header, onLaterPages=self.create_header)
        
        buffer.seek(0)
        return buffer.getvalue()

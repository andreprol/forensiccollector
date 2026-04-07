"""
Módulo de Geração de Relatório PDF
Gera relatório profissional de coleta de evidências digitais.
"""

import os
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm, mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable, KeepTogether,
)
from reportlab.platypus.flowables import Flowable


# Cores do tema
PRIMARY_COLOR = HexColor("#1a237e")     # Azul escuro
SECONDARY_COLOR = HexColor("#283593")
ACCENT_COLOR = HexColor("#3949ab")
LIGHT_BG = HexColor("#e8eaf6")
BORDER_COLOR = HexColor("#9fa8da")
SUCCESS_COLOR = HexColor("#2e7d32")
ERROR_COLOR = HexColor("#c62828")
TEXT_COLOR = HexColor("#212121")
GRAY_TEXT = HexColor("#616161")


class SignatureLine(Flowable):
    """Flowable para linha de assinatura."""
    def __init__(self, width=200, label="Assinatura"):
        Flowable.__init__(self)
        self.width = width
        self.label = label

    def draw(self):
        self.canv.setStrokeColor(black)
        self.canv.setLineWidth(0.5)
        self.canv.line(0, 20, self.width, 20)
        self.canv.setFont("Helvetica", 8)
        center_x = self.width / 2
        self.canv.drawCentredString(center_x, 5, self.label)

    def wrap(self, available_width, available_height):
        return self.width, 40


def _get_styles():
    """Retorna estilos customizados para o relatório."""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=18,
        textColor=PRIMARY_COLOR,
        alignment=TA_CENTER,
        spaceAfter=6,
        fontName="Helvetica-Bold",
    ))
    styles.add(ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=11,
        textColor=SECONDARY_COLOR,
        alignment=TA_CENTER,
        spaceAfter=12,
    ))
    styles.add(ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=PRIMARY_COLOR,
        spaceBefore=16,
        spaceAfter=8,
        fontName="Helvetica-Bold",
        borderWidth=0,
        borderPadding=0,
    ))
    styles.add(ParagraphStyle(
        "SubSection",
        parent=styles["Heading3"],
        fontSize=11,
        textColor=ACCENT_COLOR,
        spaceBefore=10,
        spaceAfter=4,
        fontName="Helvetica-Bold",
    ))
    styles.add(ParagraphStyle(
        "BodyText2",
        parent=styles["Normal"],
        fontSize=9,
        textColor=TEXT_COLOR,
        alignment=TA_JUSTIFY,
        spaceAfter=4,
        leading=13,
    ))
    styles.add(ParagraphStyle(
        "HashText",
        parent=styles["Normal"],
        fontSize=7.5,
        fontName="Courier",
        textColor=TEXT_COLOR,
        spaceAfter=2,
    ))
    styles.add(ParagraphStyle(
        "SmallGray",
        parent=styles["Normal"],
        fontSize=7,
        textColor=GRAY_TEXT,
        alignment=TA_CENTER,
    ))
    styles.add(ParagraphStyle(
        "FooterStyle",
        parent=styles["Normal"],
        fontSize=7,
        textColor=GRAY_TEXT,
        alignment=TA_CENTER,
    ))

    return styles


def generate_report(results, case_path, case_info):
    """
    Gera relatório PDF profissional.
    
    Args:
        results: Dicionário de resultados do processamento
        case_path: Caminho da pasta do caso
        case_info: Informações do caso
    
    Returns:
        Caminho do arquivo PDF gerado
    """
    styles = _get_styles()
    report_filename = f"Relatorio_Caso_{case_info.get('numero_processo', 'SN')}.pdf"
    report_path = os.path.join(case_path, "relatorios", report_filename)
    now = datetime.now()

    doc = SimpleDocTemplate(
        report_path,
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
    )

    story = []

    # ── Cabeçalho ──
    story.append(Spacer(1, 1 * cm))
    story.append(Paragraph("⚖", ParagraphStyle("Icon", parent=styles["Title"], fontSize=28, alignment=TA_CENTER, spaceAfter=4)))
    story.append(Paragraph("RELATÓRIO DE COLETA DE EVIDÊNCIAS DIGITAIS", styles["ReportTitle"]))
    story.append(Paragraph("Procedimento conforme ISO 27037 e Lei 13.964/2019 (Pacote Anticrime)", styles["ReportSubtitle"]))
    story.append(HRFlowable(width="100%", thickness=2, color=PRIMARY_COLOR, spaceAfter=12))

    # ── Informações do Caso ──
    story.append(Paragraph("1. INFORMAÇÕES DO CASO", styles["SectionHeader"]))

    caso_data = [
        ["Número do Processo:", case_info.get("numero_processo", "N/I")],
        ["Descrição:", case_info.get("descricao", "N/I")],
        ["Coletor Responsável:", case_info.get("nome_coletor", "N/I")],
        ["Matrícula/Identificação:", case_info.get("matricula", "N/I")],
        ["Data/Hora da Coleta:", case_info.get("data_hora", now.strftime("%d/%m/%Y %H:%M:%S"))],
        ["Data/Hora do Relatório:", now.strftime("%d/%m/%Y %H:%M:%S")],
        ["Local de Armazenamento:", case_path],
    ]

    col_widths = [5.5 * cm, 11.5 * cm]
    t = Table(caso_data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
        ("TEXTCOLOR", (0, 0), (0, -1), PRIMARY_COLOR),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (0, -1), "RIGHT"),
        ("ALIGN", (1, 0), (1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t)

    # ── Resumo ──
    story.append(Paragraph("2. RESUMO DA COLETA", styles["SectionHeader"]))
    resumo = results.get("resumo", {})

    def _fmt_size(b):
        if b == 0:
            return "0 B"
        units = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        s = float(b)
        while s >= 1024 and i < len(units) - 1:
            s /= 1024
            i += 1
        return f"{s:.2f} {units[i]}"

    resumo_data = [
        ["Total de Arquivos:", str(resumo.get("total_arquivos", 0))],
        ["Processados com Sucesso:", str(resumo.get("processados", 0))],
        ["Erros:", str(resumo.get("erros", 0))],
        ["Tamanho Total:", _fmt_size(resumo.get("tamanho_total", 0))],
    ]
    t2 = Table(resumo_data, colWidths=col_widths)
    t2.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
        ("TEXTCOLOR", (0, 0), (0, -1), PRIMARY_COLOR),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (0, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    story.append(t2)

    # ── Detalhamento dos Arquivos ──
    story.append(Paragraph("3. DETALHAMENTO DAS EVIDÊNCIAS", styles["SectionHeader"]))

    for idx, arq in enumerate(results.get("arquivos", []), 1):
        elements = []
        meta = arq.get("metadados", {})

        elements.append(Paragraph(
            f"3.{idx} — {meta.get('nome_arquivo', 'Arquivo desconhecido')}",
            styles["SubSection"]
        ))

        # Status
        status = arq.get("status", "desconhecido")
        if status == "sucesso":
            status_text = f'<font color="green">✅ Integridade verificada</font>'
        elif status == "erro_integridade":
            status_text = f'<font color="red">❌ FALHA DE INTEGRIDADE</font>'
        else:
            status_text = f'<font color="red">❌ Erro: {arq.get("erro", "desconhecido")}</font>'

        file_data = [
            ["Nome:", meta.get("nome_arquivo", "N/I")],
            ["Caminho Original:", meta.get("caminho_original", "N/I")],
            ["Tamanho:", meta.get("tamanho_legivel", "N/I")],
            ["Tipo:", meta.get("tipo_arquivo", "N/I")],
            ["Data Criação:", meta.get("data_criacao", "N/I")],
            ["Data Modificação:", meta.get("data_modificacao", "N/I")],
        ]

        t3 = Table(file_data, colWidths=col_widths)
        t3.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), LIGHT_BG),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ALIGN", (0, 0), (0, -1), "RIGHT"),
            ("GRID", (0, 0), (-1, -1), 0.3, BORDER_COLOR),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ]))
        elements.append(t3)

        # Hash
        elements.append(Spacer(1, 4))
        elements.append(Paragraph(
            f"<b>Hash SHA-256 (original):</b>  {arq.get('hash_sha256_original', 'N/I')}",
            styles["HashText"]
        ))
        elements.append(Paragraph(
            f"<b>Hash SHA-256 (cópia):</b>     {arq.get('hash_sha256_copia', 'N/I')}",
            styles["HashText"]
        ))
        elements.append(Paragraph(status_text, styles["BodyText2"]))

        # Metadados específicos
        especificos = meta.get("metadados_especificos", {})
        if especificos:
            elements.append(Paragraph("<b>Metadados Específicos:</b>", styles["BodyText2"]))
            meta_lines = _format_metadata_for_pdf(especificos)
            for line in meta_lines:
                elements.append(Paragraph(line, styles["HashText"]))

        elements.append(Spacer(1, 8))
        story.append(KeepTogether(elements))

    # ── Cadeia de Custódia ──
    story.append(PageBreak())
    story.append(Paragraph("4. CADEIA DE CUSTÓDIA", styles["SectionHeader"]))
    story.append(Paragraph(
        "Este documento registra a cadeia de custódia das evidências digitais coletadas. "
        "Todas as evidências foram processadas seguindo procedimentos forenses padronizados, "
        "conforme ISO 27037:2012 (Diretrizes para identificação, coleta, aquisição e "
        "preservação de evidências digitais) e em conformidade com a Lei 13.964/2019 "
        "(Pacote Anticrime) que alterou o Código de Processo Penal brasileiro.",
        styles["BodyText2"]
    ))
    story.append(Spacer(1, 6))

    custody_data = [
        ["Etapa", "Descrição", "Data/Hora", "Responsável"],
        [
            "1. Identificação",
            "Evidências digitais identificadas e selecionadas para coleta",
            case_info.get("data_hora", now.strftime("%d/%m/%Y %H:%M")),
            case_info.get("nome_coletor", "N/I"),
        ],
        [
            "2. Coleta",
            "Arquivos copiados para mídia de destino com verificação de integridade",
            now.strftime("%d/%m/%Y %H:%M"),
            case_info.get("nome_coletor", "N/I"),
        ],
        [
            "3. Hash",
            f"Hash SHA-256 calculado para {resumo.get('total_arquivos', 0)} arquivo(s)",
            now.strftime("%d/%m/%Y %H:%M"),
            "Forensic Collector (automático)",
        ],
        [
            "4. Preservação",
            "Cópia de segurança criada com criptografia BitLocker",
            now.strftime("%d/%m/%Y %H:%M"),
            case_info.get("nome_coletor", "N/I"),
        ],
        [
            "5. Relatório",
            "Relatório de coleta gerado com todos os metadados e hashes",
            now.strftime("%d/%m/%Y %H:%M"),
            "Forensic Collector (automático)",
        ],
    ]

    custody_widths = [2.5 * cm, 8 * cm, 3.5 * cm, 3 * cm]
    tc = Table(custody_data, colWidths=custody_widths)
    tc.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY_COLOR),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, LIGHT_BG]),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(tc)

    # ── Declaração ──
    story.append(Spacer(1, 20))
    story.append(Paragraph("5. DECLARAÇÃO", styles["SectionHeader"]))
    story.append(Paragraph(
        f"Declaro que as evidências digitais descritas neste relatório foram coletadas "
        f"por mim, <b>{case_info.get('nome_coletor', '________________')}</b>, "
        f"matrícula/identificação <b>{case_info.get('matricula', '________________')}</b>, "
        f"no dia <b>{case_info.get('data_hora', now.strftime('%d/%m/%Y'))}</b>, "
        f"seguindo os procedimentos forenses padronizados, com preservação da cadeia de "
        f"custódia e verificação de integridade por hash SHA-256.",
        styles["BodyText2"]
    ))

    # ── Assinaturas ──
    story.append(Spacer(1, 2 * cm))

    sig_table = Table(
        [[
            SignatureLine(200, f"{case_info.get('nome_coletor', 'Coletor Responsável')}\nMatrícula: {case_info.get('matricula', '___')}"),
            Spacer(50, 1),
            SignatureLine(200, "Testemunha / Autoridade"),
        ]],
        colWidths=[6.5 * cm, 3 * cm, 6.5 * cm],
    )
    story.append(sig_table)

    # ── Rodapé info ──
    story.append(Spacer(1, 1.5 * cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=BORDER_COLOR, spaceAfter=4))
    story.append(Paragraph(
        f"Relatório gerado automaticamente por Forensic Collector v1.0 em {now.strftime('%d/%m/%Y às %H:%M:%S')}",
        styles["SmallGray"]
    ))
    story.append(Paragraph(
        "Este documento possui caráter técnico-pericial e deve ser preservado junto às evidências coletadas.",
        styles["SmallGray"]
    ))

    # Build
    doc.build(story)
    return report_path


def _format_metadata_for_pdf(data, prefix="", max_depth=3):
    """Formata dicionário de metadados em linhas legíveis para o PDF."""
    lines = []
    if max_depth <= 0:
        return lines

    if isinstance(data, dict):
        for key, value in data.items():
            full_key = f"{prefix}{key}" if not prefix else f"{prefix}.{key}"
            if isinstance(value, dict):
                lines.append(f"<b>{full_key}:</b>")
                lines.extend(_format_metadata_for_pdf(value, f"  {full_key}", max_depth - 1))
            elif isinstance(value, (list, tuple)):
                lines.append(f"<b>{full_key}:</b> {', '.join(str(v) for v in value)}")
            else:
                lines.append(f"<b>{full_key}:</b> {value}")
    return lines

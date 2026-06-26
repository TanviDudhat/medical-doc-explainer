from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import io
from datetime import datetime


def generate_pdf_report(doc_type, extracted, explanations, confidence_result):
    """
    Generates a PDF report of the explained medical document.
    Returns PDF as bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=inch*0.75, leftMargin=inch*0.75,
                            topMargin=inch*0.75, bottomMargin=inch*0.75)

    styles = getSampleStyleSheet()
    elements = []

    # Title style
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=20,
        textColor=colors.HexColor('#1a1a2e'),
        spaceAfter=6,
        alignment=TA_CENTER
    )

    # Subtitle style
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey,
        spaceAfter=20,
        alignment=TA_CENTER
    )

    # Section heading style
    heading_style = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=13,
        textColor=colors.HexColor('#1a1a2e'),
        spaceBefore=16,
        spaceAfter=8
    )

    # Normal text style
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#333333'),
        spaceAfter=6,
        leading=16
    )

    # Warning style
    warning_style = ParagraphStyle(
        'Warning',
        parent=styles['Normal'],
        fontSize=9,
        textColor=colors.HexColor('#856404'),
        spaceAfter=6
    )

    # --- Header ---
    elements.append(Paragraph("🏥 Medical Document Explainer", title_style))
    elements.append(Paragraph(f"Report generated on {datetime.now().strftime('%d %B %Y, %I:%M %p')}", subtitle_style))
    elements.append(Spacer(1, 10))

    # --- Disclaimer ---
    disclaimer = Paragraph(
        "⚠️ DISCLAIMER: This report is for informational purposes only and does not constitute medical advice. "
        "Always consult a qualified doctor for medical decisions.",
        warning_style
    )
    disclaimer_table = Table([[disclaimer]], colWidths=[6.5*inch])
    disclaimer_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fff3cd')),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#ffc107')),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(disclaimer_table)
    elements.append(Spacer(1, 16))

    # --- Document Type ---
    doc_label = "Lab Report" if doc_type == "lab_report" else "Prescription"
    elements.append(Paragraph(f"Document Type: {doc_label}", heading_style))

    # --- Confidence ---
    confidence = confidence_result.get("confidence", "unknown")
    conf_color = {'high': '#28a745', 'medium': '#ffc107', 'low': '#dc3545'}.get(confidence, '#333333')
    conf_style = ParagraphStyle('Conf', parent=styles['Normal'], fontSize=10,
                                 textColor=colors.HexColor(conf_color), spaceAfter=8)
    elements.append(Paragraph(f"Extraction Confidence: {confidence.upper()}", conf_style))

    # --- Results Table (lab report) ---
    if doc_type == "lab_report" and extracted:
        elements.append(Paragraph("Test Results", heading_style))

        table_data = [["Test", "Value", "Unit", "Status"]]
        for item in extracted:
            status = item.get("status", "unknown")
            table_data.append([
                item["test"].upper(),
                str(item["value"]),
                item.get("unit", ""),
                status.upper()
            ])

        result_table = Table(table_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        result_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a1a2e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))

        # Colour abnormal rows red
        for i, item in enumerate(extracted, start=1):
            if item.get("status") == "abnormal":
                result_table.setStyle(TableStyle([
                    ('TEXTCOLOR', (3, i), (3, i), colors.HexColor('#dc3545')),
                    ('FONTNAME', (3, i), (3, i), 'Helvetica-Bold'),
                ]))

        elements.append(result_table)
        elements.append(Spacer(1, 16))

    # --- Prescription items ---
    elif doc_type == "prescription" and extracted:
        elements.append(Paragraph("Prescription Items", heading_style))
        for item in extracted:
            elements.append(Paragraph(f"• {item['raw_line']}", normal_style))
        elements.append(Spacer(1, 16))

    # --- Explanation ---
    if explanations:
        elements.append(Paragraph("Explanation in Plain Language", heading_style))
        explanation_text = explanations[0]["explanation"] if explanations else ""
        # Split by newlines to preserve paragraph breaks
        for para in explanation_text.split("\n"):
            if para.strip():
                elements.append(Paragraph(para.strip(), normal_style))
        elements.append(Spacer(1, 16))

    # --- Footer ---
    footer_style = ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8,
                                   textColor=colors.grey, alignment=TA_CENTER)
    elements.append(Spacer(1, 20))
    elements.append(Paragraph(
        "Generated by Medical Document Explainer | Built with LangChain, ChromaDB, Groq, and Streamlit",
        footer_style
    ))

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
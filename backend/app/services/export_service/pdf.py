from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer

LETTERS = "ABCD"

def _p(text: str | None) -> str:
    """Make text safe for reportlab's mini-HTML (escapes < > &, keeps line breaks)."""
    return escape(text or "").replace("\n", "<br/>")


def _footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(2 * cm, 1.2 * cm, "Made with QuizBook")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


def build_quiz_pdf(quiz, with_answers: bool) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4, title=quiz.title,
        leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
    )

    base = getSampleStyleSheet()
    title_style = ParagraphStyle("title", parent=base["Title"], fontSize=20, spaceAfter=4)
    sub_style = ParagraphStyle("sub", parent=base["Normal"], textColor=colors.grey, alignment=1)
    q_style = ParagraphStyle("q", parent=base["Normal"], fontSize=11, leading=15, spaceBefore=6)
    opt_style = ParagraphStyle("opt", parent=base["Normal"], fontSize=10.5, leading=14, leftIndent=18)
    note_style = ParagraphStyle(
        "note", parent=base["Normal"], fontSize=9.5, leading=13, leftIndent=18, textColor=colors.HexColor("#334155")
    )
    answer_style = ParagraphStyle(
        "ans", parent=note_style, textColor=colors.HexColor("#15803d"), fontName="Helvetica-Bold"
    )

    questions = list(quiz.questions)
    story = [Paragraph(_p(quiz.title), title_style)]

    if with_answers:
        story.append(Paragraph("TEACHER COPY - ANSWER KEY", sub_style))
    else:
        story.append(Paragraph("Name: ______________________&nbsp;&nbsp;&nbsp; Date: ____________&nbsp;&nbsp;&nbsp; "
                               f"Score: ______ / {len(questions)}", sub_style))
    story.append(Spacer(1, 14))

    for number, q in enumerate(questions, start=1):
        block = [Paragraph(f"<b>{number}.</b> {_p(q.question_text)}", q_style)]

        if q.options:
            for j, option in enumerate(q.options):
                text = f"{LETTERS[j]}. {_p(option)}"
                if with_answers and j == q.correct_index:
                    block.append(Paragraph(f"<b>{text} &nbsp;(correct)</b>", ParagraphStyle(
                        "good", parent=opt_style, textColor=colors.HexColor("#15803d"))))
                else:
                    block.append(Paragraph(text, opt_style))
        elif q.question_type == "short_answer" and not with_answers:
            block.append(Spacer(1, 6))
            block.append(Paragraph("_" * 75, opt_style))
            block.append(Paragraph("_" * 75, opt_style))

        if with_answers:
            if not q.options:
                block.append(Paragraph(f"Answer: {_p(q.answer_text)}", answer_style))
            if q.explanation:
                block.append(Paragraph(f"<b>Explanation:</b> {_p(q.explanation)}", note_style))
            source = q.document_title or ""
            if q.page_number:
                source += f", page {q.page_number}"
            if source:
                block.append(Paragraph(f"<i>Source: {_p(source)}</i>", note_style))

        story.append(KeepTogether(block + [Spacer(1, 10)]))

    doc.build(story, onFirstPage=_footer, onLaterPages=_footer)
    return buffer.getvalue()
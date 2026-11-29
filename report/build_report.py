"""Genera el reporte PDF de una página para la Práctica 2."""
import os
import math
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "output" / "pdf" / "Practica-02-reporte.pdf"
TEAM_NUMBER = os.environ.get("TEAM_NUMBER", "2")
INK = HexColor("#143642")
ACCENT = HexColor("#1B998B")
PANEL = HexColor("#EDF5F3")
LEFT, RIGHT = 46, 566


def paragraph(c, text, style, x, y, width):
    item = Paragraph(text, style)
    _, height = item.wrap(width, 1000)
    item.drawOn(c, x, y - height)
    return y - height


def box(c, x, y, width, title, subtitle):
    c.setFillColor(PANEL)
    c.roundRect(x, y, width, 38, 5, fill=1, stroke=0)
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 8.2)
    c.drawCentredString(x + width / 2, y + 23, title)
    c.setFont("Helvetica", 7.1)
    c.drawCentredString(x + width / 2, y + 10, subtitle)


def arrow(c, x1, y1, x2, y2):
    c.setStrokeColor(ACCENT)
    c.setLineWidth(1.25)
    c.line(x1, y1, x2, y2)
    angle = math.atan2(y2 - y1, x2 - x1)
    for offset in (-0.5, 0.5):
        c.line(x2, y2, x2 - 6 * math.cos(angle + offset), y2 - 6 * math.sin(angle + offset))


def draw_architecture(c, y):
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(LEFT, y, "Arquitectura")
    y -= 55
    box(c, 46, y, 104, "OpenSSH", "start_logging.sh / 30 s")
    box(c, 184, y, 104, "S3", "batches/ ~1 KiB")
    box(c, 322, y, 244, "Step Functions", "Lambda inicio > split > Map > classify > Choice")
    arrow(c, 150, y + 19, 184, y + 19)
    arrow(c, 288, y + 19, 322, y + 19)
    lower = y - 90
    box(c, 184, lower, 156, "SecurityAlerts", "Lambda write-alert / Retry")
    box(c, 410, lower, 156, "Logs + GSI LastModified", "Lambda write-log / Retry")
    arrow(c, 403, y, 262, lower + 38)
    arrow(c, 488, y, 488, lower + 38)
    c.setFillColor(INK)
    c.setFont("Helvetica", 8)
    c.drawString(300, y - 30, "sospechosas")
    c.drawString(495, y - 30, "normales")
    bottom = lower - 80
    box(c, 184, bottom, 156, "Lambda get-alerts", "GET /alerts")
    box(c, 410, bottom, 156, "Lambda get-logs", "GET /logs?top=N / Query")
    arrow(c, 262, lower, 262, bottom + 38)
    arrow(c, 488, lower, 488, bottom + 38)
    c.setFillColor(ACCENT)
    c.setFont("Helvetica-Bold", 9)
    c.drawCentredString(375, bottom - 20, "API Gateway - HTTP API")
    return bottom - 30


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUTPUT), pagesize=letter)
    c.setTitle("Práctica 2 - Logging System")
    c.setAuthor("David Valdez; Vittorio Catino; Juan Pablo Gutiérrez")

    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(LEFT, 748, "Práctica 2: Logging System")
    c.setFont("Helvetica", 10)
    c.drawString(LEFT, 728, "Desarrollo en la Nube · Prof. Marcela Rosales · 1 de octubre de 2026")
    c.setFont("Helvetica-Bold", 9.5)
    c.drawString(LEFT, 708, f"Equipo: {TEAM_NUMBER}")
    c.setFont("Helvetica", 9.5)
    c.drawString(LEFT + 106, 708, "David Valdez · Vittorio Catino · Juan Pablo Gutiérrez")
    c.setStrokeColor(ACCENT)
    c.setLineWidth(2)
    c.line(LEFT, 695, RIGHT, 695)

    body = (
        "Se implementó un sistema serverless para ingerir y clasificar logs de OpenSSH. "
        "El script <b>start_logging.sh</b> lee el archivo línea por línea, forma lotes de "
        "aproximadamente 1 KiB y los sube a Amazon S3 cada 30 segundos. Esta cadencia permite "
        "observar la llegada gradual de los objetos y cumple el mínimo solicitado. Cuando llega "
        "un archivo con el prefijo <b>batches/</b>, una notificación de S3 invoca una Lambda que "
        "inicia una ejecución de AWS Step Functions.\n\n"
        "La máquina descarga el lote con una Lambda y lo divide en líneas. Un estado <b>Map</b> "
        "procesa cada línea por separado; la clasificación marca como sospechosos los mensajes "
        "que contienen <i>Invalid user</i> o <i>POSSIBLE BREAK-IN ATTEMPT</i>. Después, un "
        "estado <b>Choice</b> dirige cada resultado a la escritura correspondiente: los sospechosos "
        "van a <b>SecurityAlerts</b> y los normales a <b>Logs</b>. Ambas tareas incluyen Retry "
        "exponencial para errores de throttling.\n\n"
        "La tabla Logs incluye el GSI <b>RecentLogsByLastModified</b>, con partición fija y la "
        "hora real de llegada a S3 como clave de ordenamiento. Por ello, <b>GET /logs?top=N</b> "
        "hace Query descendente con Limit, sin Scan. El HTTP API también expone <b>GET /alerts</b>, "
        "que entrega id, timestamp, host, log y severity. CloudFormation crea toda la arquitectura "
        "y <b>teardown.sh</b> elimina los recursos al terminar la demostración."
    )
    style = ParagraphStyle("body", fontName="Helvetica", fontSize=9.25, leading=12.4, textColor=INK)
    y = paragraph(c, body, style, LEFT, 680, RIGHT - LEFT)
    y = draw_architecture(c, y - 22)
    c.setFillColor(HexColor("#5D7077"))
    c.setFont("Helvetica", 7.5)
    c.drawString(LEFT, 35, "Reporte técnico · La evidencia de AWS se muestra en el video demostrativo.")
    c.drawRightString(RIGHT, 35, "1 / 1")
    c.save()
    words = len(" ".join(body.replace("<b>", "").replace("</b>", "").replace("<i>", "").replace("</i>", "").split()).split())
    print(f"Reporte creado: {OUTPUT} ({words} palabras; equipo: {TEAM_NUMBER})")


if __name__ == "__main__":
    main()

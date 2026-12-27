"""Müşteri analiz ve senaryo raporları (PDF / Excel)."""
import io
from datetime import datetime
from xml.sax.saxutils import escape
import matplotlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from . import config as C, engine

NOTE = ("Akademik prototiptir. Otomatik onay/ret vermez. Model, kaynağı ayrıntılı belgelenmemiş "
        "herkese açık bir veri setiyle (Credit Risk Dataset) eğitilmiştir ve veride yapay kalıplar vardır; gerçek başvurulara genellenemez.")


def _fonts():
    d = matplotlib.get_data_path() + "/fonts/ttf/"          # Türkçe karakter destekli, matplotlib ile gelir
    pdfmetrics.registerFont(TTFont("TR", d + "DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("TR-B", d + "DejaVuSans-Bold.ttf"))


def _table(rows):
    t = Table(rows, hAlign="LEFT", repeatRows=1)
    t.setStyle(TableStyle([("FONTNAME", (0, 0), (-1, -1), "TR"), ("FONTNAME", (0, 0), (-1, 0), "TR-B"),
                           ("FONTSIZE", (0, 0), (-1, -1), 9), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                           ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), .4, colors.HexColor("#CBD5E1"))]))
    return t


def _app_rows(app):
    rows = [["Alan", "Değer"]]
    for k, v in app.items():
        rows.append([C.LABELS.get(k, k), C.TR_VALUES.get(v, v) if isinstance(v, str) else ("-" if v is None else f"{v:,.2f}".rstrip("0").rstrip("."))])
    return rows


def customer_pdf(label, app, pd_, threshold, expl, scenarios=None):
    _fonts()
    ss = getSampleStyleSheet()
    for s in ss.byName.values():
        s.fontName = "TR-B" if s.name.startswith(("Title", "Heading")) else "TR"
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title="Kredi Riski Tahminleme Analiz Raporu")
    side = "eşiğin ÜSTÜNDE (ek inceleme önerilir)" if pd_ > threshold else "eşiğin ALTINDA"
    story = [Paragraph("Kredi Riski Tahminleme - Başvuru Analiz Raporu", ss["Title"]),
             Paragraph(f"Başvuru: {escape(label)} | Tarih: {datetime.now():%d.%m.%Y %H:%M}", ss["Normal"]), Spacer(1, 10),
             _table([["Temerrüt olasılığı", "Risk sınıfı", "Risk puanı*", "İnceleme eşiği"],
                     [f"%{pd_*100:.1f}", engine.risk_class(pd_), f"{engine.points(pd_):.1f} / 100 (teknik: {int(engine.score(pd_))})", f"%{threshold*100:.2f}"]]),
             Spacer(1, 6), Paragraph(f"Sonuç: tahmin {side}. Nihai karar banka çalışanına aittir.", ss["Normal"]),
             Paragraph("*Puan akademik amaçlı bir dönüşümdür; Findeks veya banka kredi notu değildir.", ss["Normal"]),
             Paragraph("En etkili beş faktör", ss["Heading2"])]
    story += [Paragraph(s, ss["Normal"]) for s in engine.sentences(expl)]
    story.append(Paragraph("Katkılar modelin davranışını açıklar; nedensellik veya yüzde puan etkisi değildir.", ss["Italic"]))
    if scenarios is not None and len(scenarios):
        story += [Paragraph("Senaryo karşılaştırması", ss["Heading2"]),
                  _table([list(scenarios.columns)] + scenarios.astype(str).values.tolist())]
    story += [Paragraph("Başvuru bilgileri", ss["Heading2"]), _table(_app_rows(app)), Spacer(1, 10), Paragraph(NOTE, ss["Normal"])]
    doc.build(story)
    return buf.getvalue()


def excel(label, app, pd_, threshold, expl, scenarios=None):
    wb = Workbook()

    def sheet(ws, rows):
        for r in rows:
            ws.append(r)
        for c in ws[1]:
            c.font, c.fill, c.alignment = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="0F172A"), Alignment(wrap_text=True)
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = 26
    ws = wb.active
    ws.title = "Özet"
    sheet(ws, [["Gösterge", "Değer"], ["Başvuru", label], ["Temerrüt olasılığı", pd_], ["Risk eşiği", threshold],
               ["Risk sınıfı", engine.risk_class(pd_)], ["Puan (0-100)", round(engine.points(pd_), 1)], ["Akademik risk puanı", int(engine.score(pd_))], ["Not", NOTE]])
    ws["B2"].data_type = "s"            # '=' ile başlayan etiket formül olarak çalışmasın
    ws["B3"].number_format = ws["B4"].number_format = "0.00%"
    sheet(wb.create_sheet("Başvuru"), _app_rows(app))
    sheet(wb.create_sheet("Faktörler"), [["Değişken", "Değer", "Log-odds katkısı"]] + [[r.ad, r.deger, round(r.katki, 4)] for r in expl.itertuples()])
    if scenarios is not None and len(scenarios):
        sheet(wb.create_sheet("Senaryolar"), [list(scenarios.columns)] + scenarios.values.tolist())
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()

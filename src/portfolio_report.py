"""Professional two-page PDF executive report, reused by four projects."""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak

NAVY=colors.HexColor('#17364B')
GRAY=colors.HexColor('#526779')
TEAL=colors.HexColor('#087F8C')


def make_report(path, title, subtitle, metrics, findings, recommendations, limitations, plots, source):
    path=Path(path)
    doc=SimpleDocTemplate(str(path), pagesize=A4, title=title, author='Data Analysis Portfolio',
                          leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.4*cm,bottomMargin=1.6*cm)
    styles={
        'tag':ParagraphStyle('tag',fontName='Helvetica',fontSize=9,leading=12,textColor=GRAY,spaceAfter=8),
        'title':ParagraphStyle('title',fontName='Helvetica-Bold',fontSize=23,leading=27,textColor=NAVY,spaceAfter=10),
        'heading':ParagraphStyle('heading',fontName='Helvetica-Bold',fontSize=14,leading=18,textColor=NAVY,spaceBefore=10,spaceAfter=6),
        'body':ParagraphStyle('body',fontName='Helvetica',fontSize=10,leading=14,textColor=NAVY,spaceAfter=7)
    }
    story=[]
    def para(text,style='body'):
        story.append(Paragraph(escape(str(text)),styles[style]))
    def bullet(items):
        for text in items: para('• '+str(text))
    para('MULTI-DOMAIN DATA ANALYSIS PORTFOLIO','tag')
    para(title,'title');para(subtitle,'tag');para('Executive summary','heading')
    rows=[[Paragraph(escape(str(k)),styles['tag']),Paragraph(escape(str(v)),styles['body'])] for k,v in metrics.items()]
    table=Table(rows,colWidths=[8.4*cm,8.7*cm])
    table.setStyle(TableStyle([('ROWBACKGROUNDS',(0,0),(-1,-1),[colors.HexColor('#EAF3F5'),colors.white]),
                               ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),5),
                               ('BOTTOMPADDING',(0,0),(-1,-1),4)]))
    story.append(table)
    para('Key findings','heading');bullet(findings)
    para('Recommended next steps','heading');bullet(recommendations)
    para('Limitations','heading');bullet(limitations)
    para('Source: '+source,'tag')
    story.append(PageBreak());para('Visual evidence','title')
    for chart_path,caption in plots:
        img=Image(str(chart_path));img._restrictSize(17.15*cm,10.0*cm)
        story.append(img);para(caption,'tag')
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor('#CADBE0'));canvas.line(1.8*cm,1.3*cm,19.2*cm,1.3*cm)
        canvas.setFillColor(GRAY);canvas.setFont('Helvetica',8)
        canvas.drawString(1.8*cm,.9*cm,'Data analysis portfolio');canvas.drawRightString(19.2*cm,.9*cm,str(doc.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    return path

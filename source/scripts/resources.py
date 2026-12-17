from pathlib import Path
import json
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Spacer, Paragraph, Table, TableStyle
from reportlab.lib.pagesizes import A4
from xml.sax.saxutils import escape

root = Path(__file__).resolve().parents[1]
out = root / 'dist/website/resources'
out.mkdir(parents=True, exist_ok=True)
data = json.loads((root / 'src/content.json').read_text())
green = colors.HexColor('#14362d')
muted = colors.HexColor('#456156')
lines = colors.HexColor('#d7e0d6')
gold = colors.HexColor('#986222')
styles = {
 'tag': ParagraphStyle('tag',fontName='Helvetica-Bold',fontSize=9,leading=13,textColor=gold),
 'title': ParagraphStyle('title',fontName='Times-Roman',fontSize=31,leading=34,textColor=green),
 'lead': ParagraphStyle('lead',fontName='Helvetica',fontSize=11,leading=17,textColor=muted),
 'head': ParagraphStyle('head',fontName='Helvetica-Bold',fontSize=13,leading=17,textColor=green),
 'body': ParagraphStyle('body',fontName='Helvetica',fontSize=10.5,leading=16,textColor=green),
 'num': ParagraphStyle('num',fontName='Helvetica-Bold',fontSize=10,leading=16,textColor=gold,alignment=TA_CENTER),
}

def p(text,style):
    return Paragraph(escape(text),styles[style])

def furniture(canvas,doc):
    w,h=A4
    canvas.setFillColor(green)
    canvas.rect(0,h-79,w,79,fill=1,stroke=0)
    canvas.setFillColor(colors.HexColor('#efbd75'))
    canvas.setFont('Times-Bold',23)
    canvas.drawString(54,h-48,'IHES')
    canvas.setFillColor(colors.white)
    canvas.setFont('Helvetica',10)
    canvas.drawString(120,h-47,'Integrated Holistic Education Solutions')
    canvas.setStrokeColor(lines)
    canvas.line(54,56,w-54,56)
    canvas.setFillColor(muted)
    canvas.setFont('Helvetica',8.5)
    canvas.drawString(54,39,'IHES Resources')
    canvas.drawRightString(w-54,39,str(doc.page))

for r in data['resources']:
    doc=SimpleDocTemplate(str(out/(r['file']+'.pdf')),pagesize=A4,topMargin=111,bottomMargin=75,leftMargin=54,rightMargin=54,title=r['title'],author='Integrated Holistic Education Solutions')
    rows=[[p(str(n),'num'),p(item,'body')] for n,item in enumerate(r['items'],1)]
    table=Table(rows,colWidths=[33,doc.width-33])
    table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),10),('BOTTOMPADDING',(0,0),(-1,-1),10),('LINEBELOW',(0,0),(-1,-1),.45,lines)]))
    notes=Table([[''],[''],['']],colWidths=[doc.width],rowHeights=[23,23,23])
    notes.setStyle(TableStyle([('LINEBELOW',(0,0),(-1,-1),.45,lines)]))
    doc.build([p(r['category'].upper(),'tag'),Spacer(1,10),p(r['title'],'title'),Spacer(1,12),p(r['summary'],'lead'),Spacer(1,23),p('Working checklist','head'),Spacer(1,5),table,Spacer(1,20),p('Notes and next steps','head'),notes],onFirstPage=furniture,onLaterPages=furniture)

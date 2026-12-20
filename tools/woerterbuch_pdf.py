import json, unicodedata
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.units import mm
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Image, KeepTogether, FrameBreak, NextPageTemplate
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
G='/usr/share/fonts/truetype/google-fonts/ofl/'
pdfmetrics.registerFont(TTFont('Anton',G+'anton/Anton-Regular.ttf'))
pdfmetrics.registerFont(TTFont('Serif','/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'))
pdfmetrics.registerFont(TTFont('SerifI','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf'))
green=HexColor('#1f5a3a'); accent=HexColor('#c8452b'); ink=HexColor('#16301f'); paper=HexColor('#f2e6c9')
data=json.load(open('public/data/woerterbuch.json'))
def bg(c,d):
    c.saveState(); c.setFillColor(paper); c.rect(0,0,*A4,fill=1,stroke=0)
    c.setFont('Anton',9); c.setFillColor(green); c.drawString(18*mm,10*mm,'GERMANIA 1874 · WÖRTERBUCH · SO KALLT HEMMERDEN'); c.drawRightString(A4[0]-18*mm,10*mm,str(d.page)); c.restoreState()
doc=BaseDocTemplate('intern/dokumente/woerterbuch-so-kallt-hemmerden.pdf',pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=18*mm,bottomMargin=18*mm,title='So kallt Hemmerden – Das Wörterbuch der Germania',author='Jägerzug Germania 1874')
w=(A4[0]-36*mm-8*mm)/2
fr=[Frame(18*mm,18*mm,w,A4[1]-36*mm,id='l'),Frame(18*mm+w+8*mm,18*mm,w,A4[1]-36*mm,id='r')]
full=[Frame(18*mm,18*mm,A4[0]-36*mm,A4[1]-36*mm,id='f')]
doc.addPageTemplates([PageTemplate('cover',full,onPage=bg),PageTemplate('cols',fr,onPage=bg)])
H=ParagraphStyle('h',fontName='Anton',fontSize=58,leading=56,textColor=green)
L=ParagraphStyle('l',fontName='Anton',fontSize=30,leading=34,textColor=accent,spaceBefore=8,spaceAfter=2)
E=ParagraphStyle('e',fontName='Serif',fontSize=8.6,leading=11.4,textColor=ink,spaceAfter=4)
S=[Spacer(1,40*mm),Image('public/img/logo.png',38*mm,38*mm,hAlign='LEFT'),Spacer(1,10*mm),Paragraph('SO KALLT<br/>HEMMERDEN.',H),Spacer(1,8*mm),Paragraph(f'Das Wörterbuch der Germania – {len(data)} Begriffe aus Platt, Flurnamen und Spitznamen.',ParagraphStyle('x',fontName='SerifI',fontSize=13,leading=18,textColor=ink)),NextPageTemplate('cols'),FrameBreak()]
from reportlab.platypus import PageBreak
S[-1]=PageBreak()
cur=None
esc=lambda s:s.replace('&','&amp;').replace('<','&lt;')
import re
key=lambda w:re.sub(r'[^a-z]','',unicodedata.normalize('NFD',w).lower())
for d in sorted(data,key=lambda d:key(d['w'])):
    k=key(d['w'])[0].upper()
    if k!=cur: cur=k; S.append(Paragraph(k,L))
    S.append(Paragraph(f'<font name="Anton" size="11" color="#1f5a3a">{esc(d["w"]).upper()}</font> <font name="SerifI" color="#6b4f36">({esc(d["s"])}) · {esc(d["t"])}</font><br/>{esc(d["d"])}',E))
doc.build(S)
print('ok')

from pathlib import Path
import pandas as pd
from PIL import Image,ImageDraw,ImageFont
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(r'C:\Users\ultro\OneDrive\Documentos\GitHub\Atividades_Aponti');OUT=ROOT/'atividade_unidade_5_prf'/'entrega';DATA=ROOT/'atividade_unidade_3_prf'/'dados_tratados'/'base_analitica_prf_2025.csv'
df=pd.read_csv(DATA,sep=';',low_memory=False);df['acidente_fatal']=(pd.to_numeric(df.mortos,errors='coerce').fillna(0)>0).astype(int)
PURPLE='5526A8';INK='202433';MUTED='596273'
def agg(cols):
 x=df.groupby(cols,dropna=False,observed=True).agg(n=('id','size'),fatal=('acidente_fatal','sum')).reset_index();x['pct']=100*x.fatal/x.n;return x
def fi(x):return f'{int(x):,}'.replace(',','.')
def fp(x):return f'{float(x):.2f}%'.replace('.',',')
def v(x):return 'Não informado' if pd.isna(x) else str(x)
def font(sz,b=False):
 p=Path(r'C:\Windows\Fonts\arialbd.ttf' if b else r'C:\Windows\Fonts\arial.ttf');return ImageFont.truetype(str(p),sz) if p.exists() else ImageFont.load_default()
# correlation matrix
cols=['acidente_fatal','mortos','feridos','total_vitimas','pessoas','veiculos'];short=['Fatal','Mortes','Feridos','Vítimas','Pessoas','Veículos'];corr=df[cols].corr()
W,H=1100,840;im=Image.new('RGB',(W,H),'white');dr=ImageDraw.Draw(im);dr.text((35,22),'Correlação de Pearson entre variáveis numéricas',font=font(31,True),fill='#'+INK);dr.text((35,65),'Cada célula mostra r; valores próximos de +1/−1 indicam associação linear positiva/negativa.',font=font(18),fill='#'+MUTED)
startx,starty,cell=310,145,95
for j,label in enumerate(short):dr.text((startx+j*cell+8,starty-42),label,font=font(14,True),fill='#'+INK)
for i,label in enumerate(short):
 dr.text((35,starty+i*cell+25),label,font=font(16,True),fill='#'+INK)
 for j,c in enumerate(cols):
  val=float(corr.loc[cols[i],c]); x0=startx+j*cell;y0=starty+i*cell
  if val>=0:
   mix=max(0,min(1,abs(val))); base=(244,240,250); end=(85,38,168); rgb=tuple(round(base[k]*(1-mix)+end[k]*mix) for k in range(3))
  else:
   mix=min(1,abs(val));base=(255,242,242);end=(184,56,56);rgb=tuple(round(base[k]*(1-mix)+end[k]*mix) for k in range(3))
  dr.rectangle((x0,y0,x0+cell-4,y0+cell-4),fill=rgb,outline=(210,210,218),width=1)
  coltext='white' if abs(val)>.55 else '#'+INK; dr.text((x0+24,y0+34),f'{val:.2f}',font=font(18,True),fill=coltext)
dr.text((35,H-35),'Fonte: base analítica PRF 2025 do projeto. Matriz calculada por ocorrência.',font=font(15),fill='#'+MUTED);im.save(OUT/'etapa4_correlacao.png')
# doc setup
D=Document();s=D.sections[0];s.page_width=Inches(8.27);s.page_height=Inches(11.69);s.top_margin=Inches(.65);s.bottom_margin=Inches(.62);s.left_margin=Inches(.72);s.right_margin=Inches(.72)
N=D.styles['Normal'];N.font.name='Aptos';N.font.size=Pt(9.5);N.font.color.rgb=RGBColor.from_string(INK);N.paragraph_format.space_after=Pt(4)
for z in ['Title','Heading 1','Heading 2']:D.styles[z].font.name='Aptos Display'
D.styles['Title'].font.size=Pt(25);D.styles['Title'].font.color.rgb=RGBColor.from_string(INK);D.styles['Heading 1'].font.size=Pt(16);D.styles['Heading 1'].font.color.rgb=RGBColor.from_string(PURPLE);D.styles['Heading 2'].font.size=Pt(11);D.styles['Heading 2'].font.color.rgb=RGBColor.from_string(INK)
h=s.header.paragraphs[0];h.alignment=WD_ALIGN_PARAGRAPH.RIGHT;r=h.add_run('APONTI ACADEMY  |  ANÁLISE DE DADOS');r.bold=True;r.font.size=Pt(8);r.font.color.rgb=RGBColor.from_string(PURPLE)
f=s.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=f.add_run('RELATÓRIO PRF 2025  •  ETAPA 4  |  UNIDADE 5');r.font.size=Pt(8);r.font.color.rgb=RGBColor.from_string(MUTED)
def shade(c,color):
 pr=c._tc.get_or_add_tcPr();e=OxmlElement('w:shd');e.set(qn('w:fill'),color);pr.append(e)
def para(t=''):return D.add_paragraph(t)
def table(headers,rows,widths,fs=8):
 t=D.add_table(rows=1,cols=len(headers));t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for c,w in zip(t.columns,widths):c.width=Inches(w)
 for i,x in enumerate(headers):
  c=t.rows[0].cells[i];c.width=Inches(widths[i]);c.text=x;shade(c,PURPLE)
  for p in c.paragraphs:
   p.paragraph_format.space_after=Pt(0)
   for r in p.runs:r.bold=True;r.font.size=Pt(fs);r.font.color.rgb=RGBColor(255,255,255)
 for ri,row in enumerate(rows):
  cs=t.add_row().cells
  for i,x in enumerate(row):
   c=cs[i];c.width=Inches(widths[i]);c.text=str(x);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   if ri%2:shade(c,'F3F4F6')
   for p in c.paragraphs:
    p.paragraph_format.space_after=Pt(0)
    for r in p.runs:r.font.size=Pt(fs)
 return t
def ranked(rows,keycols,threshold=False):
 a=rows.sort_values(['fatal','n'],ascending=False).head(5); b=rows[rows.n>=100].sort_values(['pct','fatal'],ascending=False).head(5)
 out=[]
 for i in range(5):
  x=a.iloc[i]; y=b.iloc[i]; namex=' + '.join(v(x[k]) for k in keycols);namey=' + '.join(v(y[k]) for k in keycols)
  out.append([f'{namex}',f'{fi(x.fatal)}/{fi(x.n)}',fp(x.pct),f'{namey}',f'{fi(y.fatal)}/{fi(y.n)}',fp(y.pct)])
 return out
# Page 1
p=D.add_paragraph();r=p.add_run('ETAPA 4  |  ATIVIDADE 4 — UNIDADE 5');r.bold=True;r.font.size=Pt(9);r.font.color.rgb=RGBColor.from_string(PURPLE)
p=D.add_paragraph(style='Title');p.add_run('Combinações de fatores e correlações')
p=D.add_paragraph();r=p.add_run('Relatório de análise de acidentes em rodovias federais — PRF 2025');r.font.size=Pt(15);r.font.color.rgb=RGBColor.from_string(PURPLE)
para('Professor: Danilo Cavalcanti  |  Aluno: Wilson A. Gomes')
D.add_heading('6. Combinações de fatores',level=1)
para('Os cruzamentos ajudam a localizar grupos que merecem investigação, mas não isolam o efeito de cada variável. Os percentuais são calculados dentro de cada combinação; para rankings proporcionais, foi adotado o mínimo de 100 ocorrências. A taxa fatal global de referência é 7,18%.')
D.add_heading('Fase do dia × condição meteorológica',level=2)
c=agg(['fase_dia','condicao_metereologica']);rows=ranked(c,['fase_dia','condicao_metereologica'])
table(['Maior número de acidentes fatais','Fatais/n','% fatal','Maior % fatal (n≥100)','Fatais/n','% fatal'],rows,[1.55,.63,.48,1.72,.63,.48],6.7)
nightfog=c[(c.fase_dia.str.upper()=='PLENA NOITE')&(c.condicao_metereologica.str.contains('NEVOEIRO',case=False,na=False))].iloc[0]
nightclear=c[(c.fase_dia.str.upper()=='PLENA NOITE')&(c.condicao_metereologica.str.contains('CLARO',case=False,na=False))].iloc[0]
para(f"Plena noite + nevoeiro/neblina teve o maior percentual entre grupos com n ≥ 100: {fp(nightfog.pct)} ({fi(nightfog.fatal)}/{fi(nightfog.n)}), acima da referência global. Plena noite + céu claro concentrou o maior número de acidentes fatais: {fi(nightclear.fatal)} em {fi(nightclear.n)} ocorrências ({fp(nightclear.pct)}).")
D.add_heading('Regional da PRF × fase do dia',level=2)
r=agg(['regional','fase_dia']);rows=ranked(r,['regional','fase_dia'])
table(['Maior número de acidentes fatais','Fatais/n','% fatal','Maior % fatal (n≥100)','Fatais/n','% fatal'],rows,[1.55,.63,.48,1.72,.63,.48],6.7)
ma=r[(r.regional=='SPRF-MA')&(r.fase_dia.str.upper()=='PLENA NOITE')].iloc[0]
para(f"A combinação SPRF-MA + plena noite teve {fp(ma.pct)} ({fi(ma.fatal)}/{fi(ma.n)}). Esse resultado identifica um recorte para investigação operacional; não demonstra que a regional ou o período, por si, causem a fatalidade. As regionais são códigos administrativos PRF, não macrorregiões geográficas.")
D.add_heading('Leitura dos cruzamentos',level=2)
para('A contagem de fatalidades destaca combinações de grande volume, enquanto a proporção fatal destaca a severidade relativa dentro do grupo. Grupos menores e campos ambientais ignorados devem ser sinalizados; quando houver poucos registros, a estimativa pode variar bastante.')
# Page 2
D.add_page_break();D.add_heading('7. Correlação entre variáveis numéricas',level=1)
para('A correlação de Pearson resume a associação linear entre duas variáveis numéricas no nível da ocorrência. Ela não informa direção causal, não ajusta fatores externos e pode ser influenciada por distribuições assimétricas e zeros.')
p=D.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(OUT/'etapa4_correlacao.png'),width=Inches(6.0))
selected=[('Acidente fatal × mortos',corr.loc['acidente_fatal','mortos'],'Forte, mas esperada: a variável-alvo é definida por mortos > 0.'),('Feridos × total de vítimas',corr.loc['feridos','total_vitimas'],'Muito alta porque total de vítimas inclui feridos.'),('Acidente fatal × pessoas',corr.loc['acidente_fatal','pessoas'],'Fraca associação linear no conjunto; não mede risco individual.'),('Acidente fatal × veículos',corr.loc['acidente_fatal','veiculos'],'Fraca associação linear no conjunto; não demonstra proteção ou risco.'),('Pessoas × veículos',corr.loc['pessoas','veiculos'],'Associação positiva moderada entre contagens registradas.')]
rows=[[name,f'{r:.3f}'.replace('.',','),interp] for name,r,interp in selected]
table(['Par de variáveis','r','Interpretação'],rows,[2.1,.7,3.9],7.8)
D.add_heading('Conclusão e limites',level=2)
para('A matriz serve para descrever co-variação, não para estabelecer explicações. A correlação entre fatalidade e mortes é parcialmente tautológica, e a relação entre feridos e total de vítimas decorre da fórmula do indicador. As associações fracas entre o desfecho e pessoas/veículos não comprovam ausência de efeitos de contexto. Para avançar, é necessário modelar grupos comparáveis e acrescentar dados de exposição ao tráfego, características da via, velocidade, ocupação e condições operacionais.')
para('Fonte: base analítica PRF 2025 do projeto. Variável-alvo: acidente_fatal = 1 quando mortos > 0. Correlações calculadas por ocorrência; valores arredondados a três casas decimais.')
props=D.core_properties;props.title='Etapa 4 — Combinações e correlações EDA PRF 2025';props.author='Wilson A. Gomes';props.subject='Atividade 4 — Unidade 5'
out=OUT/'Etapa_4_Relatorio_PRF_2025.docx';D.save(out);print(out)

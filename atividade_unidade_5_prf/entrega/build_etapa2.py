from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(r'C:\Users\ultro\OneDrive\Documentos\GitHub\Atividades_Aponti')
OUT=ROOT/'atividade_unidade_5_prf'/'entrega'; DATA=ROOT/'atividade_unidade_3_prf'/'dados_tratados'/'base_analitica_prf_2025.csv'
df=pd.read_csv(DATA,sep=';',low_memory=False); df['fatal']=pd.to_numeric(df['mortos'],errors='coerce').fillna(0).gt(0)
PURPLE='5526A8'; INK='202433'; MUTED='596273'; WHITE='FFFFFF'; RED='B93838'; GRID='D9DCE3'
def agg(sub,col):
 x=sub.groupby(col,dropna=False,observed=True).agg(n=('id','size'),fatal=('fatal','sum')).reset_index(); x['pct']=100*x.fatal/x.n; return x
def fi(x): return f'{int(x):,}'.replace(',','.')
def fp(x): return f'{float(x):.2f}%'.replace('.',',')
def font(sz,b=False):
 p=Path(r'C:\Windows\Fonts\arialbd.ttf' if b else r'C:\Windows\Fonts\arial.ttf'); return ImageFont.truetype(str(p),sz) if p.exists() else ImageFont.load_default()
# chart function
def chart(title,subtitle,rows,label,filename):
 W,H=1400,570; im=Image.new('RGB',(W,H),'#'+WHITE); d=ImageDraw.Draw(im); d.text((42,24),title,font=font(31,True),fill='#'+INK); d.text((42,68),subtitle,font=font(18),fill='#'+MUTED)
 L,R,T,B=350,1130,135,485; mx=max(rows['n'].max(),1); pts=[]
 for tick in range(5):
  y=B-int((B-T)*tick/4); d.line((L,y,R,y),fill='#'+GRID,width=1)
 for i,(_,r) in enumerate(rows.iterrows()):
  gap=(B-T)/len(rows); y0=T+int(gap*i); ymid=int(y0+gap*.42); bw=int((R-L-170)*r.n/mx)
  d.text((42,y0+4),str(r[label])[:38],font=font(18),fill='#'+INK); d.rounded_rectangle((L,y0+3,L+bw,y0+28),radius=5,fill='#'+PURPLE); d.text((L+bw+8,y0+4),fi(r.n),font=font(16,True),fill='#'+INK)
  d.text((R+86,y0+4),fp(r.pct),font=font(15,True),fill='#'+RED)
 # rate dots legend, labels listed to the right of bar; this is a row chart, percentages shown directly
 d.text((42,H-38),'Barra = ocorrências  |  Percentual fatal = acidentes fatais ÷ acidentes do grupo',font=font(16),fill='#'+MUTED)
 im.save(OUT/filename)
monthly=agg(df,'mes').sort_values('mes'); chart('Volume e proporção fatal por mês','Acidentes registrados em cada mês de 2025',monthly.assign(mes=monthly.mes.map({1:'Jan',2:'Fev',3:'Mar',4:'Abr',5:'Mai',6:'Jun',7:'Jul',8:'Ago',9:'Set',10:'Out',11:'Nov',12:'Dez'})),'mes','etapa2_mensal.png')
week=agg(df,'dia_semana'); order=['SEGUNDA-FEIRA','TERÇA-FEIRA','QUARTA-FEIRA','QUINTA-FEIRA','SEXTA-FEIRA','SÁBADO','DOMINGO']; week['ord']=week.dia_semana.str.upper().map({v:i for i,v in enumerate(order)}); week=week.sort_values('ord'); chart('Acidentes por dia da semana','Volume e proporção fatal por dia em 2025',week,'dia_semana','etapa2_semana.png')
# Word document
D=Document(); s=D.sections[0]; s.page_width=Inches(8.27); s.page_height=Inches(11.69); s.top_margin=Inches(.62); s.bottom_margin=Inches(.6); s.left_margin=Inches(.7); s.right_margin=Inches(.7)
normal=D.styles['Normal']; normal.font.name='Aptos'; normal.font.size=Pt(9.5); normal.font.color.rgb=RGBColor.from_string(INK); normal.paragraph_format.space_after=Pt(4)
for nm in ['Title','Heading 1','Heading 2']: D.styles[nm].font.name='Aptos Display'
D.styles['Title'].font.size=Pt(25); D.styles['Title'].font.color.rgb=RGBColor.from_string(INK); D.styles['Heading 1'].font.size=Pt(16); D.styles['Heading 1'].font.color.rgb=RGBColor.from_string(PURPLE); D.styles['Heading 2'].font.size=Pt(11); D.styles['Heading 2'].font.color.rgb=RGBColor.from_string(INK)
h=s.header.paragraphs[0]; h.alignment=WD_ALIGN_PARAGRAPH.RIGHT; r=h.add_run('APONTI ACADEMY  |  ANÁLISE DE DADOS'); r.bold=True; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(PURPLE)
f=s.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=f.add_run('RELATÓRIO PRF 2025  •  ETAPA 2  |  UNIDADE 5'); r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(MUTED)
def shade(c,color):
 pr=c._tc.get_or_add_tcPr(); x=OxmlElement('w:shd'); x.set(qn('w:fill'),color); pr.append(x)
def para(txt=''): return D.add_paragraph(txt)
def table(headers,rows,widths,fs=8):
 t=D.add_table(rows=1,cols=len(headers)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
 for col,w in zip(t.columns,widths): col.width=Inches(w)
 for i,x in enumerate(headers):
  c=t.rows[0].cells[i]; c.width=Inches(widths[i]); c.text=str(x); shade(c,PURPLE)
  for p in c.paragraphs:
   p.paragraph_format.space_after=Pt(0)
   for r in p.runs:r.bold=True;r.font.size=Pt(fs);r.font.color.rgb=RGBColor(255,255,255)
 for ri,row in enumerate(rows):
  cells=t.add_row().cells
  for i,x in enumerate(row):
   c=cells[i]; c.width=Inches(widths[i]); c.text=str(x); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   if ri%2:shade(c,'F3F4F6')
   for p in c.paragraphs:
    p.paragraph_format.space_after=Pt(0)
    for r in p.runs:r.font.size=Pt(fs)
 return t
def ranks(sub,col,label):
 x=agg(sub,col); vol=x.sort_values(['fatal','n'],ascending=False).head(5); rate=x[x.n>=100].sort_values(['pct','fatal'],ascending=False).head(5)
 def fmt(r): return f"{r[label]} — {fi(r.fatal)} fatal / {fi(r.n)} acidentes ({fp(r.pct)})"
 return [[fmt(a),fmt(b)] for (_,a),(_,b) in zip(vol.iterrows(),rate.iterrows())]
# Page 1
p=D.add_paragraph(); r=p.add_run('ETAPA 2  |  ATIVIDADE 2 — UNIDADE 5'); r.bold=True;r.font.size=Pt(9);r.font.color.rgb=RGBColor.from_string(PURPLE)
p=D.add_paragraph(style='Title');p.add_run('Estatística descritiva e padrões territoriais')
p=D.add_paragraph();r=p.add_run('Relatório de análise de acidentes em rodovias federais — PRF 2025');r.font.size=Pt(15);r.font.color.rgb=RGBColor.from_string(PURPLE)
para('Professor: Danilo Cavalcanti  |  Aluno: Wilson A. Gomes')
D.add_heading('3. Estatística descritiva',level=1)
para('As variáveis de contagem são assimétricas: a média fica acima da mediana em pessoas, veículos, feridos e vítimas. Isso indica que a maior parte das ocorrências envolve poucos elementos, enquanto um conjunto menor concentra valores elevados. Os máximos devem ser lidos como registros extremos e conferidos antes de qualquer conclusão.')
rows=[]
for c,lbl in [('pessoas','Pessoas envolvidas'),('veiculos','Veículos'),('mortos','Mortos'),('feridos','Feridos'),('total_vitimas','Total de vítimas')]:
 s0=pd.to_numeric(df[c],errors='coerce').dropna(); rows.append([lbl,fi(s0.count()),f'{s0.mean():.2f}'.replace('.',','),fi(s0.median()),fi(s0.quantile(.75)),fi(s0.max())])
table(['Variável','Registros','Média','Mediana','Q3','Máximo'],rows,[1.65,1.0,.85,.85,.65,.8],8)
no_death=int((~df.fatal).sum()); para(f"Em {fi(no_death)} ocorrências ({fp(100*no_death/len(df))}) não houve morte registrada. A mediana de mortos por ocorrência é zero; por isso, a distribuição dos óbitos é concentrada em zero e tem cauda à direita.")
D.add_heading('Leitura dos indicadores',level=2)
for a,b in [('Acidentes fatais','5.210 ocorrências com ao menos uma morte; esse total não é o mesmo que as 6.043 mortes.'),('Percentual fatal','7,18% dos acidentes registrados tiveram pelo menos uma morte.'),('Letalidade operacional','6,74% das vítimas computadas eram mortes; o denominador é o total de mortos e feridos leves/graves.')]:
 p=D.add_paragraph(style='List Bullet'); rr=p.add_run(a+': ');rr.bold=True;p.add_run(b)
para('Fonte: base analítica PRF 2025 do projeto. Estatísticas calculadas sobre ocorrências registradas, sem ponderação por exposição ao tráfego.')
# Page 2
a=D.add_page_break(); D.add_heading('4. Rankings territoriais',level=1)
para('Os quadros comparam volume de acidentes fatais e proporção fatal. A coluna de proporção considera apenas grupos com pelo menos 100 acidentes para evitar destacar percentuais de bases muito pequenas. Cada linha informa fatais e total do grupo.')
for title,sub,col,label in [('Unidades da Federação',df,'uf','uf'),('Rodovias federais',df,'br_formatada','br_formatada')]:
 D.add_heading(title,level=2)
 table(['Maior volume de acidentes fatais','Maior proporção fatal (n ≥ 100)'],ranks(sub,col,label),[3.35,3.35],7.8)
# Munis unique by UF
mun=df.groupby(['uf','municipio'],dropna=False,observed=True).agg(n=('id','size'),fatal=('fatal','sum')).reset_index(); mun['pct']=100*mun.fatal/mun.n; mun['local']=mun['municipio'].fillna('Não informado').astype(str)+' / '+mun['uf'].astype(str)
D.add_heading('Municípios (identificados com a UF)',level=2)
# rank helper for preaggregated groups
vol=mun.sort_values(['fatal','n'],ascending=False).head(5); rate=mun[mun.n>=100].sort_values(['pct','fatal'],ascending=False).head(5)
rows=[]
for (_,x),(_,y) in zip(vol.iterrows(),rate.iterrows()): rows.append([f"{x.local} — {fi(x.fatal)}/{fi(x.n)} ({fp(x.pct)})",f"{y.local} — {fi(y.fatal)}/{fi(y.n)} ({fp(y.pct)})"])
table(['Maior volume fatal','Maior proporção (n ≥ 100)'],rows,[3.35,3.35],7.5)
para('Leitura: rankings por volume destacam a quantidade de ocorrências fatais; rankings proporcionais mostram a fração fatal dentro de cada grupo. Nenhum dos dois, isoladamente, mede risco por veículo ou quilômetro percorrido. Municípios homônimos foram separados pela UF.')
# Page 3
a=D.add_page_break();D.add_heading('5. Séries temporais',level=1)
para('A distribuição temporal mostra como os registros e o percentual de acidentes fatais mudaram ao longo de 2025. Meses com maior volume não são necessariamente os meses com maior proporção fatal.')
p=D.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(OUT/'etapa2_mensal.png'),width=Inches(6.65))
months=[]
for _,r in monthly.iterrows(): months.append([str(int(r.mes)).zfill(2),fi(r.n),fi(r.fatal),fp(r.pct)])
table(['Mês','Acidentes','Fatais','% fatal'],months,[1.0,1.5,1.5,1.5],7.6)
mvol=monthly.loc[monthly.n.idxmax()]; mrate=monthly.loc[monthly.pct.idxmax()]
para(f"Dezembro teve o maior volume: {fi(mvol.n)} ocorrências e {fi(mvol.fatal)} fatais. Maio teve a maior proporção fatal: {fp(mrate.pct)} ({fi(mrate.fatal)} de {fi(mrate.n)}).")
# weekday chart and table
D.add_page_break()
D.add_heading('6. Distribuição por dia da semana',level=1)
para('A comparação semanal complementa a série mensal. Contagens e percentuais mostram a distribuição dos registros por dia, sem ajuste pelo fluxo de tráfego.')
p=D.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run().add_picture(str(OUT/'etapa2_semana.png'),width=Inches(6.65))
week_rows=[[str(r.dia_semana).title(),fi(r.n),fi(r.fatal),fp(r.pct)] for _,r in week.iterrows()]
table(['Dia da semana','Acidentes','Fatais','% fatal'],week_rows,[2.1,1.25,1.25,1.25],7.6)
sat=week[week.dia_semana.str.upper()=='SÁBADO'].iloc[0];sun=week[week.dia_semana.str.upper()=='DOMINGO'].iloc[0]
para(f"Sábado ({fp(sat.pct)}) e domingo ({fp(sun.pct)}) apresentaram percentuais fatais acima da taxa global de 7,18%. Essa diferença é descritiva; sem volume de tráfego por dia e horário, não permite concluir que cada viagem de fim de semana seja mais arriscada.")
D.add_heading('Continuidade',level=2)
para('Na próxima etapa, o relatório avançará para os cruzamentos entre tipo e causa do acidente, condições ambientais e demais variáveis, mantendo visíveis o tamanho de cada grupo e a diferença entre volume e proporção fatal.')
props=D.core_properties;props.title='Etapa 2 — Estatística descritiva e padrões territoriais PRF 2025';props.author='Wilson A. Gomes';props.subject='Atividade 2 — Unidade 5'
out=OUT/'Etapa_2_Relatorio_PRF_2025.docx';D.save(out);print(out)

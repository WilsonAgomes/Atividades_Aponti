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
OUT=ROOT/'atividade_unidade_4_prf'/'entrega'/'outputs'/'atividade5'
DATA=ROOT/'atividade_unidade_3_prf'/'dados_tratados'/'base_analitica_prf_2025.csv'
df=pd.read_csv(DATA,sep=';',low_memory=False)
df['fatal']=pd.to_numeric(df['mortos'],errors='coerce').fillna(0).gt(0)
df['faixa']=pd.cut(pd.to_numeric(df['hora'],errors='coerce'),bins=[-1,5,11,17,23],labels=['00–05h59','06–11h59','12–17h59','18–23h59'])
PURPLE='5526A8'; LIGHT='EEE8F7'; INK='202433'; MUTED='596273'; WHITE='FFFFFF'; RED='B93838'; GRID='D9DCE3'
def agg(sub,col):
 x=sub.groupby(col,dropna=False,observed=True).agg(n=('id','size'),fatal=('fatal','sum')).reset_index(); x['pct']=100*x.fatal/x.n; return x
def fmt_i(v): return f'{int(v):,}'.replace(',','.')
def fmt_p(v): return f'{float(v):.2f}%'.replace('.',',')
def val(v): return 'Não informado' if pd.isna(v) or str(v).strip()=='' else str(v).strip()
def font(sz,bold=False):
 p=Path(r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf')
 return ImageFont.truetype(str(p),sz) if p.exists() else ImageFont.load_default()

# Monthly chart: bars are accident volume, line is fatal proportion.
monthly=agg(df,'mes').sort_values('mes')
W,H=1400,660; im=Image.new('RGB',(W,H),'#'+WHITE); d=ImageDraw.Draw(im)
d.text((45,24),'Acidentes e percentual fatal por mês',font=font(32,True),fill='#'+INK)
d.text((45,70),'Barras: acidentes registrados  |  Linha: acidentes fatais / acidentes do mês',font=font(19),fill='#'+MUTED)
L,R,T,B=95,1290,135,550; maxn=monthly.n.max(); maxp=monthly.pct.max()
for tick in range(0,5):
 y=B-int((B-T)*tick/4); d.line((L,y,R,y),fill='#'+GRID,width=1); d.text((20,y-10),fmt_i(maxn*tick/4),font=font(15),fill='#'+MUTED)
pts=[]
for i,(_,r) in enumerate(monthly.iterrows()):
 x=L+int((R-L)*i/11); bh=int((B-T)*r.n/maxn); d.rectangle((x-24,B-bh,x+24,B),fill='#'+PURPLE)
 y=T+int((B-T)*(1-r.pct/(maxp*1.15))); pts.append((x,y)); d.text((x-8,B+12),str(int(r['mes'])),font=font(16),fill='#'+INK)
for a,b in zip(pts,pts[1:]): d.line((a[0],a[1],b[0],b[1]),fill='#'+RED,width=5)
for x,y in pts: d.ellipse((x-6,y-6,x+6,y+6),fill='#'+RED)
d.text((L,T-28),fmt_i(maxn),font=font(14),fill='#'+MUTED); d.text((R-120,T-28),fmt_p(maxp),font=font(14),fill='#'+RED)
im.save(OUT/'mensal.png')

# Word layout
D=Document(); sec=D.sections[0]; sec.page_width=Inches(8.27); sec.page_height=Inches(11.69); sec.top_margin=Inches(.58); sec.bottom_margin=Inches(.55); sec.left_margin=Inches(.62); sec.right_margin=Inches(.62)
normal=D.styles['Normal']; normal.font.name='Aptos'; normal.font.size=Pt(9.2); normal.font.color.rgb=RGBColor.from_string(INK); normal.paragraph_format.space_after=Pt(4)
for s in ['Title','Heading 1','Heading 2']:
 D.styles[s].font.name='Aptos Display'
D.styles['Title'].font.size=Pt(25); D.styles['Title'].font.color.rgb=RGBColor.from_string(INK)
D.styles['Heading 1'].font.size=Pt(16); D.styles['Heading 1'].font.color.rgb=RGBColor.from_string(PURPLE)
D.styles['Heading 2'].font.size=Pt(11); D.styles['Heading 2'].font.color.rgb=RGBColor.from_string(INK)
h=sec.header.paragraphs[0]; h.alignment=WD_ALIGN_PARAGRAPH.RIGHT; rr=h.add_run('APONTI ACADEMY  |  ANÁLISE DE DADOS'); rr.bold=True; rr.font.size=Pt(8); rr.font.color.rgb=RGBColor.from_string(PURPLE)
f=sec.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER; rr=f.add_run('EDA PRF 2025  •  Etapa 5  |  Atividade 5 — Unidade 4'); rr.font.size=Pt(8); rr.font.color.rgb=RGBColor.from_string(MUTED)
def para(text='',style=None): return D.add_paragraph(text,style=style)
def head(t,l=1): D.add_heading(t,level=l)
def shade(cell,fill):
 tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),fill); tcPr.append(shd)
def table(headers,rows,widths=None,fs=8):
 t=D.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'; t.autofit=False
 if widths:
  for col,w in zip(t.columns,widths): col.width=Inches(w)
 for i,x in enumerate(headers):
  c=t.rows[0].cells[i]; c.text=str(x); shade(c,PURPLE); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
  for p in c.paragraphs:
   p.paragraph_format.space_after=Pt(1)
   for r in p.runs: r.bold=True; r.font.color.rgb=RGBColor(255,255,255); r.font.size=Pt(fs)
 for ri,row in enumerate(rows):
  cells=t.add_row().cells
  if widths:
   for c,w in zip(cells,widths): c.width=Inches(w)
  for i,x in enumerate(row):
   c=cells[i]; c.text=str(x); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   if ri%2: shade(c,'F3F4F6')
   for p in c.paragraphs:
    p.paragraph_format.space_after=Pt(0); p.paragraph_format.space_before=Pt(0)
    for r in p.runs: r.font.size=Pt(fs)
 return t
def top_pair(col):
 x=agg(df,col); count=x.sort_values(['fatal','n'],ascending=False).head(5)
 rate=x[x.n>=100].sort_values(['pct','fatal'],ascending=False).head(5)
 return count,rate
def rows_stat(x,colname): return [[val(r[colname]),fmt_i(r.n),fmt_i(r.fatal),fmt_p(r.pct)] for _,r in x.iterrows()]
def pct_name(s): return str(s).replace('_',' ').title()

# Page 1: scope and definitions
p=D.add_paragraph(); rr=p.add_run('ETAPA 5  |  ATIVIDADE 5 — UNIDADE 4'); rr.bold=True; rr.font.size=Pt(9); rr.font.color.rgb=RGBColor.from_string(PURPLE)
p=D.add_paragraph(style='Title'); p.add_run('Respostas às perguntas analíticas')
p=D.add_paragraph(); rr=p.add_run('Acidentes em rodovias federais brasileiras — PRF 2025'); rr.font.size=Pt(16); rr.font.color.rgb=RGBColor.from_string(PURPLE)
para('Professor: Danilo Cavalcanti  |  Aluno: Wilson A. Gomes')
head('Objetivo e critérios de leitura')
para('Esta etapa responde às sete perguntas refinadas no material da Unidade 4, comparando volume de acidentes e proporção fatal por localização, período e características da ocorrência. As conclusões descrevem os registros da PRF em 2025; não medem risco por viagem nem demonstram causalidade.')
para(f"A base contém {fmt_i(len(df))} acidentes, {fmt_i(df['fatal'].sum())} acidentes fatais e {fmt_i(df['mortos'].sum())} mortes. Acidente fatal foi definido como ocorrência com mortos > 0. Proporção fatal = acidentes fatais ÷ acidentes do grupo × 100.")
para('Para rankings de proporção, foram considerados grupos com pelo menos 100 registros, conforme o critério da planilha de perguntas. Grupos menores não são interpretados como zero: ficam fora do ranking para reduzir instabilidade. O numerador e o denominador são apresentados junto aos percentuais.')
head('Síntese dos resultados')
for label,text in [
 ('Localização. ','MG liderou em acidentes fatais entre UFs (647); MA teve maior proporção entre UFs com n ≥ 100 (18,70%). BR-101 liderou em fatais (682); BR-423 teve maior proporção entre BRs com n ≥ 100 (21,86%).'),
 ('Mês e horário. ','Dezembro teve maior volume mensal (6.788); maio, maior proporção mensal (8,27%). O maior percentual mês-faixa foi maio, 00–05h59 (13,99%; n=736).'),
 ('Tipo e causa. ','Colisão frontal teve mais fatais (1.396); atropelamento de pedestre, maior proporção por tipo (29,51%). “Suicídio (presumido)” teve 55,79% entre causas com n ≥ 100.'),
 ('Clima e pista. ','Nevoeiro/neblina teve 10,85% fatais. Pista simples: 9,86% na base completa e 31,28% em colisões frontais.'),
 ('Fase do dia. ','Amanhecer (11,20%) e plena noite (10,18%) superaram pleno dia (5,07%). Em colisões frontais na pista simples, noite e dia ficaram próximos: 31,54% e 30,56%.'),
]:
 p=para(); p.paragraph_format.left_indent=Inches(.12); p.paragraph_format.space_after=Pt(5); r=p.add_run(label); r.bold=True; p.add_run(text)
para('Os resultados detalhados e os denominadores aparecem nas páginas seguintes.')

# Page 2: geography
D.add_page_break(); head('1. Localização: UF e BR')
para('As duas ordenações respondem a perguntas diferentes: quantidade de acidentes fatais destaca o volume; proporção fatal compara fatalidades dentro do total de acidentes do grupo. O segundo ranking aplica o corte mínimo de 100 acidentes.')
ufc,ufr=top_pair('uf'); brc,brr=top_pair('br_formatada')
head('Unidades da Federação',2)
table(['Top por quantidade fatal','Acidentes','Fatais','% fatal'],rows_stat(ufc,'uf'),[2.55,1.1,1.0,1.1],8)
para('Maiores proporções (UF com n ≥ 100):',style=None)
table(['UF','Acidentes','Fatais','% fatal'],rows_stat(ufr,'uf'),[2.55,1.1,1.0,1.1],8)
head('Rodovias federais',2)
table(['Top por quantidade fatal','Acidentes','Fatais','% fatal'],rows_stat(brc,'br_formatada'),[2.55,1.1,1.0,1.1],8)
para('Maiores proporções (BR com n ≥ 100):')
table(['BR','Acidentes','Fatais','% fatal'],rows_stat(brr,'br_formatada'),[2.55,1.1,1.0,1.1],8)
para('Leitura: rankings de proporção podem variar com o perfil das rodovias e com o local; não controlam fluxo, extensão dos trechos ou veículos-quilômetro. Para comparar risco, esses denominadores de exposição são necessários.')

# Page 3: month-hour
D.add_page_break(); head('2. Mês e faixa horária')
para('Faixas definidas na planilha: 00–05h59, 06–11h59, 12–17h59 e 18–23h59. A matriz traz proporção fatal e tamanho de cada grupo. O gráfico abaixo acompanha volume mensal e proporção fatal.')
D.add_picture(str(OUT/'mensal.png'),width=Inches(6.45))
monthly=agg(df,'mes').sort_values('mes'); maxn=monthly.loc[monthly.n.idxmax()]; maxp=monthly.loc[monthly.pct.idxmax()]
para(f"Maior volume mensal: dezembro, {fmt_i(maxn.n)} acidentes e {fmt_i(maxn.fatal)} fatais. Maior proporção mensal: maio, {fmt_p(maxp.pct)} ({fmt_i(maxp.fatal)} de {fmt_i(maxp.n)}).")
mx=df.groupby(['mes','faixa'],observed=True).agg(n=('id','size'),fatal=('fatal','sum')).reset_index(); mx['pct']=100*mx.fatal/mx.n
wide=[]
for m in range(1,13):
 r=[mx[(mx.mes==m)&(mx.faixa==f)].iloc[0] for f in ['00–05h59','06–11h59','12–17h59','18–23h59']]
 wide.append([f'{m:02d}']+[f"{fmt_p(z.pct)}\n(n={fmt_i(z.n)})" for z in r])
head('Matriz mês × faixa horária',2)
table(['Mês','00–05h59','06–11h59','12–17h59','18–23h59'],wide,[.55,1.58,1.58,1.58,1.58],7.1)
maxcombo=mx.loc[mx.pct.idxmax()]; maxvolcombo=mx.loc[mx.n.idxmax()]
para(f"Pico percentual: {int(maxcombo.mes):02d} × {maxcombo.faixa}, {fmt_p(maxcombo.pct)} ({fmt_i(maxcombo.fatal)}/{fmt_i(maxcombo.n)}). Maior grupo: {int(maxvolcombo.mes):02d} × {maxvolcombo.faixa}, {fmt_i(maxvolcombo.n)} acidentes.")

# Page 4: type and cause
D.add_page_break(); head('3. Tipo de acidente e causa registrada')
para('A proporção fatal aqui é a fração de ocorrências do grupo com ao menos uma morte. “Causa registrada” é uma classificação da ocorrência e não deve ser interpretada, isoladamente, como prova de causa e efeito.')
for title,col in [('Tipo de acidente','tipo_acidente'),('Causa registrada','causa_acidente')]:
 head(title,2); c,r=top_pair(col)
 rows=[]
 for i in range(5):
  a=c.iloc[i]; b=r.iloc[i]
  rows.append([f"{i+1}. {val(a[col])}\n{fmt_i(a.n)} acc. | {fmt_i(a.fatal)} fatais",f"{i+1}. {val(b[col])}\n{fmt_i(b.n)} acc. | {fmt_i(b.fatal)} fatais",fmt_p(b.pct)])
 table(['Mais fatais (volume)','Maior % fatal (n ≥ 100)','% fatal'],rows,[2.45,3.35,1.0],7.3)
 if col=='tipo_acidente':
  frontal=agg(df[df[col].str.contains('FRONTAL',case=False,na=False)],col)
  para(f"Resposta: colisão frontal teve a maior quantidade de acidentes fatais ({fmt_i(int(c.iloc[0].fatal))}); atropelamento de pedestre apresentou a maior proporção entre tipos com n ≥ 100 ({fmt_p(float(r.iloc[0].pct))}). As duas categorias também concentram grande volume de fatalidades.")
 else:
  para(f"Resposta: ausência de reação do condutor liderou em número de acidentes fatais ({fmt_i(int(c.iloc[0].fatal))}). Entre causas com n ≥ 100, “{val(r.iloc[0][col])}” teve a maior proporção ({fmt_p(float(r.iloc[0].pct))}; {fmt_i(r.iloc[0].fatal)}/{fmt_i(r.iloc[0].n)}). A classificação não prova mecanismo causal.")

# Page 5: weather, piste, day phase and conclusion
D.add_page_break(); head('4. Clima e tipo de pista')
wx=agg(df,'condicao_metereologica'); wc=wx.sort_values('fatal',ascending=False).head(5); wr=wx[wx.n>=100].sort_values('pct',ascending=False).head(5)
head('Condição meteorológica',2)
rows=[]
for i in range(5):
 a=wc.iloc[i]; b=wr.iloc[i]; rows.append([val(a.condicao_metereologica),fmt_i(a.n),fmt_i(a.fatal),val(b.condicao_metereologica),fmt_p(b.pct),f"{fmt_i(b.fatal)}/{fmt_i(b.n)}"])
table(['Mais fatais: clima','Acid.','Fatais','Maior % (n ≥100)','% fatal','Fatais/n'],rows,[1.58,.7,.7,1.72,.75,1.0],7.1)
para('No total, nevoeiro/neblina registrou 10,85% (60/553), acima de céu claro (7,37%; 3.419/46.375). Ao separar por pista, céu claro: pista simples 10,03% (2.272/22.642), dupla 5,06% (982/19.392), múltipla 3,80% (165/4.341). Nevoeiro/neblina: simples 12,16% (40/329), dupla 9,90% (19/192); outros cruzamentos pequenos não sustentam ranking estável.')
head('Tipo de pista e colisões frontais',2)
fr=df[df['tipo_acidente'].str.contains('COLISÃO FRONTAL',case=False,na=False)]
pall=agg(df,'tipo_pista'); pfront=agg(fr,'tipo_pista')
pr=[]
for pista in ['SIMPLES','DUPLA','MÚLTIPLA']:
 a=pall[pall.tipo_pista.str.contains(pista,case=False,na=False)].iloc[0]; b=pfront[pfront.tipo_pista.str.contains(pista,case=False,na=False)].iloc[0]
 pr.append([pista.title(),f"{fmt_p(a.pct)} ({fmt_i(a.fatal)}/{fmt_i(a.n)})",f"{fmt_p(b.pct)} ({fmt_i(b.fatal)}/{fmt_i(b.n)})"])
table(['Pista','Base completa: % (fatais/n)','Colisão frontal: % (fatais/n)'],pr,[1.3,2.75,3.0],7.5)
para('Resposta: pista simples apresenta maior proporção fatal na base completa e no recorte frontal. O padrão se mantém dentro desse recorte, mas pode refletir diferenças de geometria, velocidade, fluxo e localização que não foram controladas.')
head('5. Fase do dia: base total e colisão frontal em pista simples',2)
sub=df[df['tipo_acidente'].str.contains('COLISÃO FRONTAL',case=False,na=False)&df['tipo_pista'].str.contains('SIMPLES',case=False,na=False)]
phase=agg(df,'fase_dia'); phase2=agg(sub,'fase_dia'); order=['PLENO DIA','AMANHECER','ANOITECER','PLENA NOITE']
pr=[]
for fase in order:
 a=phase[phase.fase_dia.str.upper()==fase].iloc[0]; b=phase2[phase2.fase_dia.str.upper()==fase].iloc[0]
 pr.append([fase.title(),f"{fmt_p(a.pct)} ({fmt_i(a.fatal)}/{fmt_i(a.n)})",f"{fmt_p(b.pct)} ({fmt_i(b.fatal)}/{fmt_i(b.n)})"])
table(['Fase','Base total: % (fatais/n)','Frontal + pista simples: % (fatais/n)'],pr,[1.45,2.7,2.9],7.4)
para('A diferença plena noite − pleno dia cai de 5,10 pontos percentuais na base completa (10,18% − 5,07%) para 0,98 ponto no recorte (31,54% − 30,56%). Assim, o contraste diminui bastante quando restringimos o tipo de acidente e a pista; não desaparece totalmente.')
head('Conclusão e limitações',2)
para('Os resultados respondem às perguntas por meio de volume, fatalidades e proporções com denominadores explícitos. Padrões de clima, pista, horário, tipo e local são descrições dos acidentes registrados. Sem dados de fluxo ou distância percorrida, não se estima risco por exposição; as associações não estabelecem causalidade. Categorias registradas como ignoradas e grupos pequenos devem permanecer visíveis na análise.')
para('Fonte: dados abertos da PRF, acidentes registrados em 2025; base analítica tratada do projeto. Critério e perguntas: planilha “Atividade 5 — Refinamento de Perguntas Analíticas”, Unidade 4.')
props=D.core_properties; props.title='Etapa 5 — Respostas às perguntas analíticas da EDA PRF 2025'; props.author='Wilson A. Gomes'; props.subject='Atividade 5 — Unidade 4'
out=OUT/'Etapa_5_EDA_PRF_2025.docx'; D.save(out); print(out)


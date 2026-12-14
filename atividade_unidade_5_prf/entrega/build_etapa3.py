from pathlib import Path
import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ROOT=Path(r'C:\Users\ultro\OneDrive\Documentos\GitHub\Atividades_Aponti'); OUT=ROOT/'atividade_unidade_5_prf'/'entrega'; DATA=ROOT/'atividade_unidade_3_prf'/'dados_tratados'/'base_analitica_prf_2025.csv'
df=pd.read_csv(DATA,sep=';',low_memory=False); df['fatal']=pd.to_numeric(df['mortos'],errors='coerce').fillna(0).gt(0)
PURPLE='5526A8'; INK='202433'; MUTED='596273'
def agg(sub,col):
 x=sub.groupby(col,dropna=False,observed=True).agg(n=('id','size'),fatal=('fatal','sum')).reset_index(); x['pct']=100*x.fatal/x.n; return x
def fi(x):return f'{int(x):,}'.replace(',','.')
def fp(x):return f'{float(x):.2f}%'.replace('.',',')
def val(x):return 'Não informado' if pd.isna(x) or not str(x).strip() else str(x).strip()

def top_pair(col,sub=df,threshold=100):
 x=agg(sub,col); return x.sort_values(['fatal','n'],ascending=False).head(5),x[x.n>=threshold].sort_values(['pct','fatal'],ascending=False).head(5)
def cells(x,col):return [[val(r[col]),fi(r.n),fi(r.fatal),fp(r.pct)] for _,r in x.iterrows()]
D=Document();s=D.sections[0];s.page_width=Inches(8.27);s.page_height=Inches(11.69);s.top_margin=Inches(.65);s.bottom_margin=Inches(.62);s.left_margin=Inches(.72);s.right_margin=Inches(.72)
N=D.styles['Normal'];N.font.name='Aptos';N.font.size=Pt(9.4);N.font.color.rgb=RGBColor.from_string(INK);N.paragraph_format.space_after=Pt(4)
for n in ['Title','Heading 1','Heading 2']:D.styles[n].font.name='Aptos Display'
D.styles['Title'].font.size=Pt(25);D.styles['Title'].font.color.rgb=RGBColor.from_string(INK);D.styles['Heading 1'].font.size=Pt(16);D.styles['Heading 1'].font.color.rgb=RGBColor.from_string(PURPLE);D.styles['Heading 2'].font.size=Pt(11);D.styles['Heading 2'].font.color.rgb=RGBColor.from_string(INK)
h=s.header.paragraphs[0];h.alignment=WD_ALIGN_PARAGRAPH.RIGHT;r=h.add_run('APONTI ACADEMY  |  ANÁLISE DE DADOS');r.bold=True;r.font.size=Pt(8);r.font.color.rgb=RGBColor.from_string(PURPLE)
f=s.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=f.add_run('RELATÓRIO PRF 2025  •  ETAPA 3  |  UNIDADE 5');r.font.size=Pt(8);r.font.color.rgb=RGBColor.from_string(MUTED)
def shade(c,color):
 pr=c._tc.get_or_add_tcPr();e=OxmlElement('w:shd');e.set(qn('w:fill'),color);pr.append(e)
def para(t=''):return D.add_paragraph(t)
def table(head,rows,widths,fs=8):
 t=D.add_table(rows=1,cols=len(head));t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for col,w in zip(t.columns,widths):col.width=Inches(w)
 for i,z in enumerate(head):
  c=t.rows[0].cells[i];c.width=Inches(widths[i]);c.text=z;shade(c,PURPLE)
  for p in c.paragraphs:
   p.paragraph_format.space_after=Pt(0)
   for r in p.runs:r.bold=True;r.font.size=Pt(fs);r.font.color.rgb=RGBColor(255,255,255)
 for ri,row in enumerate(rows):
  cs=t.add_row().cells
  for i,z in enumerate(row):
   c=cs[i];c.width=Inches(widths[i]);c.text=str(z);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   if ri%2:shade(c,'F3F4F6')
   for p in c.paragraphs:
    p.paragraph_format.space_after=Pt(0)
    for r in p.runs:r.font.size=Pt(fs)
 return t
def comparison(title,col,threshold=100):
 a,b=top_pair(col,threshold=threshold); rows=[]
 for i in range(max(len(a),len(b))):
  x=a.iloc[i] if i<len(a) else None; y=b.iloc[i] if i<len(b) else None
  rows.append([f"{i+1}. {val(x[col])}" if x is not None else '',f"{fi(x.fatal)}/{fi(x.n)}" if x is not None else '',f"{i+1}. {val(y[col])}" if y is not None else '',f"{fi(y.fatal)}/{fi(y.n)}" if y is not None else '',fp(y.pct) if y is not None else ''])
 D.add_heading(title,level=2)
 table(['Mais acidentes fatais','Fatais/n','Maior % fatal (n≥100)','Fatais/n','% fatal'],rows,[1.82,.82,2.25,.82,.68],7.1)
 return a,b
# page one
p=D.add_paragraph();r=p.add_run('ETAPA 3  |  ATIVIDADE 3 — UNIDADE 5');r.bold=True;r.font.size=Pt(9);r.font.color.rgb=RGBColor.from_string(PURPLE)
p=D.add_paragraph(style='Title');p.add_run('Análise bivariada: tipos, causas e ambiente')
p=D.add_paragraph();r=p.add_run('Relatório de análise de acidentes em rodovias federais — PRF 2025');r.font.size=Pt(15);r.font.color.rgb=RGBColor.from_string(PURPLE)
para('Professor: Danilo Cavalcanti  |  Aluno: Wilson A. Gomes')
D.add_heading('5. Análise bivariada: características e fatalidade',level=1)
para('Nesta etapa, compara-se o número de acidentes fatais e o percentual fatal em cada categoria. Para rankings proporcionais, o relatório considera categorias com pelo menos 100 registros. “Causa do acidente” é tratada como classificação registrada na base; a associação observada não comprova que a causa isoladamente produziu o desfecho.')
a,b=comparison('Tipo de acidente','tipo_acidente',100)
para(f"Colisão frontal registrou {fi(a.iloc[0].fatal)} acidentes fatais, o maior total entre os tipos. Atropelamento de pedestre apresentou o maior percentual fatal entre categorias com n ≥ 100: {fp(b.iloc[0].pct)} ({fi(b.iloc[0].fatal)} fatais em {fi(b.iloc[0].n)} acidentes). Colisão traseira, embora mais frequente no conjunto (14.360 registros, conforme etapa anterior), teve {fp(float(agg(df,'tipo_acidente').loc[agg(df,'tipo_acidente').tipo_acidente.str.contains('TRASEIRA',case=False,na=False),'pct'].iloc[0]))} fatais.")
a,b=comparison('Causa registrada','causa_acidente',100)
para(f"“Ausência de reação do condutor” concentrou o maior número de acidentes fatais ({fi(a.iloc[0].fatal)}). Entre categorias com n ≥ 100, “{val(b.iloc[0].causa_acidente)}” teve o maior percentual fatal: {fp(b.iloc[0].pct)} ({fi(b.iloc[0].fatal)}/{fi(b.iloc[0].n)}). A interpretação deve considerar a forma de classificação e os registros disponíveis.")
para('Leitura: frequência e proporção fatal destacam aspectos distintos. Para priorização, os dois indicadores devem ser avaliados em conjunto, com o tamanho dos grupos explícito.')
# page two
D.add_page_break();D.add_heading('5.2 Condições ambientais e período do dia',level=1)
ph=agg(df,'fase_dia').sort_values('pct',ascending=False); we=agg(df,'condicao_metereologica'); we=we[we.n>=100].sort_values('pct',ascending=False)
D.add_heading('Fase do dia e condição meteorológica',level=2)
rows=[]
for _,r in ph.iterrows():rows.append([val(r.fase_dia),fi(r.n),fi(r.fatal),fp(r.pct)])
table(['Fase do dia','Acidentes','Fatais','% fatal'],rows,[2.2,1.15,1.05,1.05],8)
rows=[]
for _,r in we.iterrows():rows.append([val(r.condicao_metereologica),fi(r.n),fi(r.fatal),fp(r.pct)])
table(['Condição meteorológica (n≥100)','Acidentes','Fatais','% fatal'],rows,[2.65,1.1,1.0,1.0],8)
para('Amanhecer (11,20%) e plena noite (10,18%) apresentaram percentuais fatais acima do pleno dia (5,07%). Entre as condições com pelo menos 100 registros, nevoeiro/neblina teve 10,85% (60/553), e céu claro 7,37% (3.419/46.375). Esses contrastes não isolam o efeito da iluminação ou do clima: fluxo, tipo de pista, velocidade e composição dos acidentes também podem variar.')
D.add_heading('Cruzamento: fase do dia × condição meteorológica',level=2)
cross=agg(df,['fase_dia','condicao_metereologica']); cross100=cross[cross.n>=100]
vol=cross.sort_values(['fatal','n'],ascending=False).head(6);rate=cross100.sort_values(['pct','fatal'],ascending=False).head(6)
rows=[]
for i in range(6):
 x=vol.iloc[i]; y=rate.iloc[i]; rows.append([f"{val(x.fase_dia)} + {val(x.condicao_metereologica)}",f"{fi(x.fatal)}/{fi(x.n)}",fp(x.pct),f"{val(y.fase_dia)} + {val(y.condicao_metereologica)}",f"{fi(y.fatal)}/{fi(y.n)}",fp(y.pct)])
table(['Mais fatalidades','Fatais/n','%','Maior % (n≥100)','Fatais/n','%'],rows,[1.65,.7,.52,1.78,.7,.52],6.7)
most=cross100.sort_values(['pct','fatal'],ascending=False).iloc[0]
para(f"O maior percentual entre combinações com n ≥ 100 foi {val(most.fase_dia).lower()} + {val(most.condicao_metereologica).lower()}: {fp(most.pct)} ({fi(most.fatal)}/{fi(most.n)}). A combinação com maior volume de fatalidades foi plena noite + céu claro, com 1.669 em 15.909 acidentes (10,49%).")
# page three
D.add_page_break();D.add_heading('5.3 Tipo de pista e uso do solo',level=1)
pi=agg(df,'tipo_pista').sort_values('pct',ascending=False)
rows=[[val(r.tipo_pista),fi(r.n),fi(r.fatal),fp(r.pct)] for _,r in pi.iterrows()]
D.add_heading('Tipo de pista',level=2);table(['Categoria','Acidentes','Fatais','% fatal'],rows,[2.2,1.15,1.05,1.05],8)
uso=agg(df,'uso_solo').sort_values('pct',ascending=False)
rows=[[val(r.uso_solo),fi(r.n),fi(r.fatal),fp(r.pct)] for _,r in uso.iterrows()]
D.add_heading('Uso do solo (categoria registrada)',level=2);table(['Categoria','Acidentes','Fatais','% fatal'],rows,[2.2,1.15,1.05,1.05],8)
para('Pistas simples tiveram 9,86% de acidentes fatais (3.424/34.733), contra 4,88% em pistas duplas (1.501/30.782) e 4,06% em pistas múltiplas (285/7.014). Na variável uso do solo, “Não” apresentou 9,11% (3.774/41.444) e “Sim” 4,62% (1.436/31.085). Os rótulos de uso do solo são reportados conforme codificados na base; não se atribui significado adicional sem validação do dicionário original.')
D.add_heading('Síntese e limites da etapa',level=2)
para('Os cruzamentos apontam diferenças importantes entre volume e proporção fatal: colisões frontais e atropelamentos de pedestre têm proporções elevadas, enquanto colisões traseiras concentram muitos registros e menor proporção fatal. Pistas simples e algumas combinações de horário/clima também se destacam. Esses padrões servem para orientar hipóteses e investigação, não para afirmar causalidade nem comparar risco por viagem.')
para('Os percentuais dependem da cobertura e da qualidade dos registros e não controlam exposição ao tráfego, velocidade, extensão do trecho, ocupação dos veículos ou fatores simultâneos. Categorias e combinações com poucos casos podem produzir proporções instáveis; por isso são informados os denominadores.')
para('Fonte: base analítica tratada do projeto, construída a partir dos dados abertos de acidentes da PRF de 2025. Definição de fatalidade: mortos > 0. Continuidade: a próxima parte do relatório consolida combinações e relações entre variáveis numéricas.')
props=D.core_properties;props.title='Etapa 3 — Análise bivariada EDA PRF 2025';props.author='Wilson A. Gomes';props.subject='Atividade 3 — Unidade 5'
out=OUT/'Etapa_3_Relatorio_PRF_2025.docx';D.save(out);print(out)

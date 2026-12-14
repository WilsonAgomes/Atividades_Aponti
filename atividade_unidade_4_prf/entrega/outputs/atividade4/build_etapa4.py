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
OUT=ROOT/'atividade_unidade_4_prf'/'entrega'/'outputs'/'atividade4'
DATA=ROOT/'atividade_unidade_3_prf'/'dados_tratados'/'base_analitica_prf_2025.csv'
PURPLE='#5526A8'; LAV='#EEE8F7'; MUTED='#596273'; INK='#202433'; GRID='#D9DCE3'; RED='#D34646'; WHITE='#FFFFFF'
df=pd.read_csv(DATA,sep=';',low_memory=False)
df['acidente_fatal']=pd.to_numeric(df['acidente_fatal'],errors='coerce').fillna(0)
def agg(col):
 g=df.groupby(col,dropna=False).agg(acidentes=('id','count'),fatais=('acidente_fatal','sum')).reset_index()
 g['pct_fatal']=100*g.fatais/g.acidentes
 return g

def font(sz,bold=False):
 candidates=[r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf',r'C:\Windows\Fonts\Aptos.ttf']
 for p in candidates:
  if Path(p).exists(): return ImageFont.truetype(p,sz)
 return ImageFont.load_default()

def chart(title, subtitle, rows, labelkey, path, maxrows=8, sortkey='acidentes', bars='acidentes'):
 W,H=1500,760; im=Image.new('RGB',(W,H),WHITE); d=ImageDraw.Draw(im)
 d.text((50,28),title,font=font(34,True),fill=INK); d.text((50,78),subtitle,font=font(21),fill=MUTED)
 selected=rows.sort_values(sortkey,ascending=False).head(maxrows).copy()
 left,right=440,1430; top=145; rowh=65; maxv=max(float(selected[bars].max()),1)
 for i,(_,r) in enumerate(selected.iterrows()):
  y=top+i*rowh
  label=str(r[labelkey]); d.text((45,y+5),label[:42],font=font(21),fill=INK)
  d.line((left,y+38,right,y+38),fill=GRID,width=1)
  bw=int((float(r[bars])/maxv)*700); d.rounded_rectangle((left,y+3,left+bw,y+34),radius=7,fill=PURPLE)
  d.text((left+bw+12,y+5),f"{int(r['acidentes']):,}".replace(',','.'),font=font(19,True),fill=INK)
  pct=float(r['pct_fatal']); d.text((1290,y+5),f'{pct:.2f}% fatal',font=font(19,True),fill=RED)
 d.text((50,H-46),'Barras = ocorrências  |  Percentual fatal = acidentes com ao menos uma morte / ocorrências do grupo',font=font(18),fill=MUTED)
 im.save(path)

ufs=agg('uf'); chart('Ocorrências por UF','Oito UFs com maior número de registros — proporção fatal ao lado',ufs,'uf',OUT/'uf.png',8,'acidentes')
fase=agg('fase_dia'); ordem=['Pleno dia','Amanhecer','Anoitecer','Plena noite']; fase['ord']=fase['fase_dia'].map({x:i for i,x in enumerate(ordem)}); fase=fase.sort_values('ord')
chart('Acidentes por fase do dia','Comparação de volume e percentual fatal; categorias conforme a base tratada',fase,'fase_dia',OUT/'fase.png',4,'acidentes')
tipos=agg('tipo_acidente'); tipos=tipos[tipos.acidentes>=500].sort_values('acidentes',ascending=False)
chart('Tipos de acidente mais frequentes','Categorias com pelo menos 500 registros; proporção fatal destacada',tipos,'tipo_acidente',OUT/'tipos.png',8,'acidentes')
week=df.assign(grupo=df['fim_de_semana'].map({0:'Dias úteis',1:'Fim de semana'})).groupby('grupo').agg(acidentes=('id','count'),fatais=('acidente_fatal','sum')).reset_index(); week['pct_fatal']=100*week.fatais/week.acidentes
chart('Dias úteis e fim de semana','Volume de registros e percentual fatal; comparação descritiva',week,'grupo',OUT/'semana.png',2,'acidentes')

# Document helpers
doc=Document(); sec=doc.sections[0]; sec.top_margin=Inches(.62); sec.bottom_margin=Inches(.62); sec.left_margin=Inches(.7); sec.right_margin=Inches(.7)
style=doc.styles['Normal']; style.font.name='Aptos'; style.font.size=Pt(10); style.font.color.rgb=RGBColor.from_string('202433'); style.paragraph_format.space_after=Pt(5)
for s in ['Title','Heading 1','Heading 2']:
 doc.styles[s].font.name='Aptos Display'
doc.styles['Heading 1'].font.color.rgb=RGBColor.from_string('5526A8'); doc.styles['Heading 1'].font.size=Pt(17)
doc.styles['Heading 2'].font.color.rgb=RGBColor.from_string('202433'); doc.styles['Heading 2'].font.size=Pt(12)
header=sec.header.paragraphs[0]; header.alignment=WD_ALIGN_PARAGRAPH.RIGHT; r=header.add_run('APONTI ACADEMY  |  ANÁLISE DE DADOS'); r.bold=True; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string('5526A8')
footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER; rr=footer.add_run('EDA PRF 2025  •  Etapa 4  |  Atividade 4 — Unidade 4'); rr.font.size=Pt(8); rr.font.color.rgb=RGBColor.from_string('596273')
def para(text='',boldlead=None):
 p=doc.add_paragraph()
 if boldlead and text.startswith(boldlead): p.add_run(boldlead).bold=True; p.add_run(text[len(boldlead):])
 else: p.add_run(text)
 return p
def heading(text,level=1): doc.add_heading(text,level=level)
def addchart(p,title,caption):
 p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run().add_picture(str(OUT/(title+'.png')),width=Inches(6.85))
 p=doc.add_paragraph(caption); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.runs[0].italic=True; p.runs[0].font.size=Pt(8); p.runs[0].font.color.rgb=RGBColor.from_string('596273')

p=doc.add_paragraph(); r=p.add_run('ETAPA 4  |  ATIVIDADE 4 — UNIDADE 4'); r.bold=True; r.font.size=Pt(9); r.font.color.rgb=RGBColor.from_string('5526A8')
p=doc.add_paragraph(style='Title'); p.add_run('Visualização dos resultados da EDA')
p=doc.add_paragraph(); r=p.add_run('Acidentes em rodovias federais brasileiras — 2025'); r.font.size=Pt(17); r.font.color.rgb=RGBColor.from_string('5526A8')
para('Professor: Danilo Cavalcanti  |  Aluno: Wilson A. Gomes')
heading('Objetivo e indicadores gerais')
para('Esta etapa apresenta os principais padrões da análise exploratória por meio de gráficos comparativos. O objetivo é facilitar a leitura conjunta do volume de ocorrências e da proporção de acidentes fatais, sem interpretar associações descritivas como causa.')
para(f"A base analítica contém {len(df):,} acidentes, {int(df.mortos.sum()):,} mortes e {int(df.total_vitimas.sum()):,} vítimas (mortos + feridos leves + feridos graves). Foram {int(df.acidente_fatal.sum()):,} acidentes fatais, equivalentes a {df.acidente_fatal.mean()*100:.2f}% dos registros.".replace(',','.'))
heading('Distribuição territorial',2)
addchart(None,'uf','Fonte: base analítica PRF 2025 do projeto. Percentuais calculados dentro de cada UF; barras mostram contagens.')
para('Leitura: as UFs com mais registros concentram maior volume absoluto, mas isso não determina que tenham a maior proporção fatal. Diferenças entre estados podem refletir fluxo, extensão da malha, composição das rodovias e cobertura dos registros. Sem denominadores de tráfego, o gráfico não mede risco por viagem ou quilômetro.')

doc.add_page_break(); heading('Período e distribuição temporal')
addchart(None,'fase','Fonte: base analítica PRF 2025 do projeto. Proporção fatal = acidentes com pelo menos uma morte / total de acidentes do grupo.')
para('Leitura: o volume se concentra em determinadas fases do dia, enquanto a proporção fatal pode seguir outro padrão. A comparação é descritiva e não controla exposição ao tráfego, iluminação, velocidade, perfil das vias ou composição dos veículos.')
addchart(None,'semana','Fonte: base analítica PRF 2025 do projeto. “Fim de semana” reúne sábado e domingo, conforme variável derivada da base.')
para('A diferença entre dias úteis e fim de semana deve ser investigada com dados de fluxo por dia e horário. Contagens e percentuais por ocorrência não mostram o risco individual de cada deslocamento.')

doc.add_page_break(); heading('Tipos de acidente e síntese')
addchart(None,'tipos','Fonte: base analítica PRF 2025 do projeto. Foram exibidas categorias com pelo menos 500 registros para reduzir a leitura de grupos muito pequenos.')
para('Leitura: tipos frequentes não são necessariamente os que apresentam maior proporção fatal. A comparação ajuda a priorizar investigação e prevenção, mas diferenças podem decorrer de velocidade, ocupação, infraestrutura e subregistro de atributos.')
heading('Conclusões visuais')
for t in [
 'Volume e proporção fatal são medidas diferentes e devem aparecer juntas na leitura dos grupos.',
 'Percentuais calculados sobre poucas ocorrências podem oscilar muito; sempre apresentar numerador e denominador.',
 'Os gráficos descrevem os registros de acidentes em rodovias federais em 2025, não todos os acidentes ocorridos no Brasil.',
 'Para comparar risco, incorporar exposição ao tráfego (veículos, fluxo ou quilômetros percorridos), além de características da via e do horário.'
]:
 p=doc.add_paragraph(style='List Bullet'); p.add_run(t)
heading('Fonte e método')
para('Fonte: dados abertos da Polícia Rodoviária Federal (PRF), acidentes de 2025; base analítica tratada do projeto. A proporção fatal foi calculada como acidentes com ao menos uma morte divididos pelo total de acidentes em cada grupo. Os resultados são exploratórios, sujeitos à cobertura e à qualidade dos campos da base; não permitem inferir causalidade.')
props=doc.core_properties; props.title='Etapa 4 — Visualização dos resultados da EDA PRF 2025'; props.author='Wilson A. Gomes'; props.subject='Atividade 4 — Unidade 4'
DOCX=OUT/'Etapa_4_EDA_PRF_2025.docx'; doc.save(DOCX); print(DOCX)


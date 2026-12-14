from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT=Path(r'C:\Users\ultro\OneDrive\Documentos\GitHub\Atividades_Aponti\atividade_unidade_5_prf\entrega')
PURPLE='5526A8'; INK='202433'; MUTED='596273'; LIGHT='F1EDF8'; WHITE='FFFFFF'
d=Document(); s=d.sections[0]; s.page_width=Inches(8.27); s.page_height=Inches(11.69); s.top_margin=Inches(.72); s.bottom_margin=Inches(.65); s.left_margin=Inches(.82); s.right_margin=Inches(.82)
normal=d.styles['Normal']; normal.font.name='Aptos'; normal.font.size=Pt(10.5); normal.font.color.rgb=RGBColor.from_string(INK); normal.paragraph_format.space_after=Pt(6)
for name in ['Title','Heading 1','Heading 2']: d.styles[name].font.name='Aptos Display'
d.styles['Title'].font.size=Pt(29); d.styles['Title'].font.color.rgb=RGBColor.from_string(INK)
d.styles['Heading 1'].font.size=Pt(17); d.styles['Heading 1'].font.color.rgb=RGBColor.from_string(PURPLE)
d.styles['Heading 2'].font.size=Pt(12); d.styles['Heading 2'].font.color.rgb=RGBColor.from_string(INK)
h=s.header.paragraphs[0]; h.alignment=WD_ALIGN_PARAGRAPH.RIGHT; r=h.add_run('APONTI ACADEMY  |  ANÁLISE DE DADOS'); r.bold=True; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(PURPLE)
f=s.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=f.add_run('RELATÓRIO PRF 2025  •  ETAPA 1  |  UNIDADE 5'); r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(MUTED)
def para(text='',style=None): return d.add_paragraph(text,style=style)
def shade(c,color):
 pr=c._tc.get_or_add_tcPr(); el=OxmlElement('w:shd'); el.set(qn('w:fill'),color); pr.append(el)
def table(headers,rows,widths,fs=9):
 t=d.add_table(rows=1,cols=len(headers)); t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
 for col,w in zip(t.columns,widths): col.width=Inches(w)
 for i,txt in enumerate(headers):
  c=t.rows[0].cells[i]; c.width=Inches(widths[i]); c.text=txt; shade(c,PURPLE); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
  for p in c.paragraphs:
   p.paragraph_format.space_after=Pt(1)
   for rr in p.runs: rr.bold=True; rr.font.color.rgb=RGBColor(255,255,255); rr.font.size=Pt(fs)
 for ri,row in enumerate(rows):
  cells=t.add_row().cells
  for i,txt in enumerate(row):
   c=cells[i]; c.width=Inches(widths[i]); c.text=str(txt); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   if ri%2: shade(c,'F4F4F6')
   for p in c.paragraphs:
    p.paragraph_format.space_after=Pt(1)
    for rr in p.runs: rr.font.size=Pt(fs)
 return t

# Page 1
p=d.add_paragraph(); r=p.add_run('ETAPA 1  |  ATIVIDADE 1 — UNIDADE 5'); r.bold=True; r.font.size=Pt(9); r.font.color.rgb=RGBColor.from_string(PURPLE)
p=d.add_paragraph(style='Title'); p.add_run('Relatório de análise de dados')
p=d.add_paragraph(); r=p.add_run('Acidentes em rodovias federais brasileiras — 2025'); r.font.size=Pt(17); r.font.color.rgb=RGBColor.from_string(PURPLE)
para('Professor: Danilo Cavalcanti  |  Aluno: Wilson A. Gomes')
d.add_heading('Sumário executivo — versão inicial',level=1)
para('Este relatório inicia a análise dos acidentes registrados pela Polícia Rodoviária Federal (PRF) em rodovias federais durante 2025. A primeira etapa estabelece o problema operacional, define o escopo da análise e organiza os indicadores globais que orientarão os próximos cruzamentos.')
para('Na base tratada do projeto, foram contabilizados 72.529 acidentes. Em 5.210 ocorrências houve pelo menos uma morte (7,18% dos registros); no conjunto foram registradas 6.043 mortes e 89.593 vítimas, considerando mortos e feridos leves e graves. Os números mostram a dimensão dos registros e servem de referência para investigar como a gravidade varia entre locais, períodos e características das ocorrências.')
d.add_heading('Indicadores globais de referência',level=2)
rows=[
 ['Acidentes registrados','72.529','Contagem das ocorrências na base.'],
 ['Acidentes fatais','5.210','Ocorrências com uma ou mais mortes.'],
 ['Percentual de acidentes fatais','7,18%','Acidentes fatais ÷ acidentes registrados.'],
 ['Mortes','6.043','Soma de óbitos registrados; uma ocorrência pode ter mais de uma morte.'],
 ['Feridos leves e graves','83.550','Soma das duas categorias de feridos.'],
 ['Total de vítimas','89.593','Mortos + feridos leves + feridos graves.'],
 ['Letalidade operacional','6,74%','Mortes ÷ total de vítimas; indicador distinto do percentual de acidentes fatais.']]
table(['Indicador','Resultado','Definição resumida'],rows,[1.65,1.05,4.0],8.3)
para('Mensagem inicial: volume de acidentes, percentual de ocorrências fatais e letalidade respondem a perguntas diferentes. O restante do relatório deverá manter essas medidas separadas.')

# Page 2
d.add_page_break(); d.add_heading('1. Problema operacional e objetivo',level=1)
d.add_heading('Problema',level=2)
para('Acidentes severos e fatais em rodovias federais geram mortes, ferimentos e demanda operacional para a PRF. A gestão precisa identificar onde e em quais condições os registros fatais se concentram para orientar análises e priorizar ações de prevenção e fiscalização.')
d.add_heading('Pergunta norteadora',level=2)
para('Como o volume de acidentes e a proporção de ocorrências fatais variam entre unidades da Federação, rodovias, municípios, tipos e causas registradas, períodos do dia e condições ambientais em 2025?')
d.add_heading('Objetivo',level=2)
para('Descrever os acidentes registrados pela PRF em 2025, calcular indicadores globais e comparar grupos por dimensões espaciais, temporais, operacionais e ambientais. Os resultados apoiarão a formulação de hipóteses e recomendações para investigação posterior.')
d.add_heading('Público e uso previsto',level=2)
table(['Parte interessada','Uso esperado das informações'],[
 ['Comando e áreas de planejamento da PRF','Identificar padrões e orientar prioridades de análise e alocação de recursos.'],
 ['Policiamento e equipes operacionais','Apoiar o planejamento de patrulhamento, fiscalização e ações preventivas.'],
 ['Gestores de infraestrutura e trânsito','Subsidiar a avaliação de trechos, condições viárias e necessidades de intervenção.'],
 ['Motoristas e sociedade','Compreender padrões observados e apoiar comunicação preventiva.']], [2.25,4.45],8.6)
d.add_heading('Escopo',level=2)
para('Período: 1º de janeiro a 31 de dezembro de 2025. Unidade de análise: ocorrência de acidente registrada pela PRF em rodovia federal. Cobertura: registros da base analítica do projeto; não representa automaticamente todos os acidentes de trânsito ocorridos no Brasil.')

# Page 3
d.add_page_break(); d.add_heading('2. Dados, definições e plano analítico',level=1)
d.add_heading('Fonte e campos de interesse',level=2)
para('Fonte: dados abertos da PRF, organizados na base analítica tratada do projeto. Os campos considerados incluem identificador da ocorrência, data, UF, BR, município, causa e tipo de acidente, fase do dia, condição meteorológica, tipo de pista, mortos, feridos leves, feridos graves, pessoas e veículos.')
d.add_heading('Definições dos indicadores',level=2)
table(['Medida','Regra de cálculo','Interpretação'],[
 ['Acidente fatal','1 se mortos > 0; caso contrário, 0.','Marca se houve ao menos uma morte na ocorrência.'],
 ['Percentual de acidentes fatais','Acidentes fatais ÷ total de acidentes × 100.','Proporção de ocorrências com ao menos uma morte.'],
 ['Total de vítimas','Mortos + feridos leves + feridos graves.','Soma das vítimas nessas três categorias; não inclui ilesos/ignorados.'],
 ['Letalidade operacional','Mortes ÷ total de vítimas × 100.','Participação das mortes no total de vítimas; não equivale ao percentual de acidentes fatais.']], [1.35,2.45,2.9],8.3)
d.add_heading('Dimensões previstas para as próximas partes',level=2)
for title,txt in [
 ('Espacial. ','UF, rodovia federal (BR) e município.'),
 ('Temporal e ambiental. ','Mês, dia da semana, fase do dia e condição meteorológica.'),
 ('Operacional. ','Tipo de acidente, causa registrada e tipo de pista.'),
 ('Relacionamentos. ','Cruzamentos entre dimensões e comparação entre volume e proporção fatal; correlações numéricas serão interpretadas com atenção à definição das variáveis.')]:
 p=d.add_paragraph(style='List Bullet'); rr=p.add_run(title); rr.bold=True; p.add_run(txt)
d.add_heading('Limites iniciais',level=2)
para('Os indicadores descrevem os registros disponíveis. Sem dados de fluxo de tráfego, distância percorrida e exposição por trecho e horário, as proporções não medem risco por veículo ou quilômetro. Diferenças observadas entre grupos não demonstram causalidade. Campos ausentes, ignorados ou sujeitos a classificação devem ser identificados durante os cruzamentos.')
para('Continuidade: as próximas etapas do relatório apresentarão estatísticas descritivas, rankings, séries temporais, cruzamentos e interpretação dos achados, mantendo numeradores e denominadores visíveis.')
props=d.core_properties; props.title='Etapa 1 — Relatório de análise de dados PRF 2025'; props.author='Wilson A. Gomes'; props.subject='Atividade 1 — Unidade 5'
out=OUT/'Etapa_1_Relatorio_PRF_2025.docx'; d.save(out); print(out)

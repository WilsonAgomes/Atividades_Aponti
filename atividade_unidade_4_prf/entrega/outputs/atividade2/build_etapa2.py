from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.section import WD_SECTION
from pathlib import Path

OUT = Path(r'C:\Users\ultro\OneDrive\Documentos\GitHub\Atividades_Aponti\atividade_unidade_4_prf\entrega\outputs\atividade2')
DOCX = OUT / 'Etapa_2_EDA_PRF_2025.docx'
PURPLE = '5526A8'
LAVENDER = 'F1ECFA'
GRAY = 'F4F5F7'
TEXT = '252631'
MUTED = '626775'
BORDER = 'D4D6DC'

doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(1.65)
sec.bottom_margin = Cm(1.65)
sec.left_margin = Cm(1.8)
sec.right_margin = Cm(1.8)
sec.header_distance = Cm(.7)
sec.footer_distance = Cm(.75)

styles = doc.styles
normal = styles['Normal']
normal.font.name = 'Aptos'
normal.font.size = Pt(10)
normal.font.color.rgb = RGBColor.from_string(TEXT)
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.12
for sname, size in [('Title', 23), ('Heading 1', 15), ('Heading 2', 11.5)]:
    st = styles[sname]
    st.font.name = 'Aptos Display' if sname in ('Title','Heading 1') else 'Aptos'
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = RGBColor.from_string('000000')
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.space_before = Pt(10 if sname != 'Title' else 0)
    st.paragraph_format.space_after = Pt(5)
# Remove the theme's decorative bottom rule from Word's built-in Title style.
title_ppr = styles['Title']._element.pPr
if title_ppr is not None:
    p_bdr = title_ppr.find(qn('w:pBdr'))
    if p_bdr is not None: title_ppr.remove(p_bdr)

# Header and footer
header = sec.header.paragraphs[0]
header.alignment = WD_ALIGN_PARAGRAPH.LEFT
r = header.add_run('APONTI ACADEMY  |  ANÁLISE DE DADOS')
r.bold = True; r.font.name = 'Aptos'; r.font.size = Pt(8); r.font.color.rgb = RGBColor.from_string(PURPLE)
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = footer.add_run('EDA PRF 2025  •  Etapa 2  |  Aponti Academy')
r.font.name = 'Aptos'; r.font.size = Pt(8); r.font.color.rgb = RGBColor.from_string(MUTED)


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = tcPr.find(qn('w:shd'))
    if shd is None:
        shd = OxmlElement('w:shd'); tcPr.append(shd)
    shd.set(qn('w:fill'), fill)

def cell_margins(cell, top=85, start=100, bottom=85, end=100):
    tc = cell._tc; tcPr = tc.get_or_add_tcPr()
    tcMar = tcPr.first_child_found_in('w:tcMar')
    if tcMar is None:
        tcMar = OxmlElement('w:tcMar'); tcPr.append(tcMar)
    for m, v in [('top',top),('start',start),('bottom',bottom),('end',end)]:
        node = tcMar.find(qn('w:'+m))
        if node is None: node = OxmlElement('w:'+m); tcMar.append(node)
        node.set(qn('w:w'), str(v)); node.set(qn('w:type'),'dxa')

def set_borders(table):
    tblPr = table._tbl.tblPr
    borders = tblPr.first_child_found_in('w:tblBorders')
    if borders is None: borders = OxmlElement('w:tblBorders'); tblPr.append(borders)
    for edge in ('top','left','bottom','right','insideH','insideV'):
        tag='w:'+edge; el=borders.find(qn(tag))
        if el is None: el=OxmlElement(tag); borders.append(el)
        el.set(qn('w:val'),'single'); el.set(qn('w:sz'),'4'); el.set(qn('w:color'),BORDER)

def repeat_header(row):
    trPr = row._tr.get_or_add_trPr(); tblHeader = OxmlElement('w:tblHeader'); tblHeader.set(qn('w:val'),'true'); trPr.append(tblHeader)

def add_table(headers, rows, widths=None, font_size=8.6):
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    set_borders(t)
    if widths:
        for col, width in zip(t.columns, widths): col.width = Cm(width)
    header = t.rows[0]; repeat_header(header)
    for j, val in enumerate(headers):
        c=header.cells[j]; c.text=str(val); shade(c,PURPLE); cell_margins(c,top=105,bottom=105)
        c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        if widths: c.width=Cm(widths[j])
        for p in c.paragraphs:
            p.paragraph_format.space_after=Pt(0)
            for run in p.runs:
                run.bold=True; run.font.name='Aptos'; run.font.size=Pt(font_size); run.font.color.rgb=RGBColor(255,255,255)
    for i, row in enumerate(rows):
        cells=t.add_row().cells
        for j, val in enumerate(row):
            c=cells[j]; c.text=str(val); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if widths: c.width=Cm(widths[j])
            cell_margins(c)
            if i%2==1: shade(c,GRAY)
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(0)
                p.paragraph_format.line_spacing=1.0
                for run in p.runs:
                    run.font.name='Aptos'; run.font.size=Pt(font_size); run.font.color.rgb=RGBColor.from_string(TEXT)
    spacer=doc.add_paragraph(); spacer.paragraph_format.space_before=Pt(0); spacer.paragraph_format.space_after=Pt(1); spacer.paragraph_format.line_spacing=Pt(2)
    return t

def heading(text, level=1):
    doc.add_heading(text, level=level)

def para(text, lead=None):
    p=doc.add_paragraph()
    if lead and text.startswith(lead):
        a=p.add_run(lead); a.bold=True
        p.add_run(text[len(lead):])
    else: p.add_run(text)
    return p

def bullet(text):
    p=doc.add_paragraph(style='List Bullet'); p.paragraph_format.left_indent=Cm(.55); p.paragraph_format.first_line_indent=Cm(-.25); p.paragraph_format.space_after=Pt(3); p.add_run(text); return p

def page():
    doc.add_page_break()

# Cover and page 1
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(5)
r=p.add_run('ETAPA 2  |  ATIVIDADE 2 — UNIDADE 4'); r.bold=True; r.font.size=Pt(9); r.font.color.rgb=RGBColor.from_string(PURPLE)
p=doc.add_paragraph(style='Title'); p.add_run('Etapa 2 da análise exploratória de dados')
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(8)
r=p.add_run('Acidentes em rodovias federais brasileiras em 2025'); r.font.size=Pt(15); r.font.color.rgb=RGBColor.from_string(PURPLE)
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(10)
r=p.add_run('Professor: Danilo Cavalcanti  |  Aluno: Wilson A. Gomes'); r.font.size=Pt(9); r.font.color.rgb=RGBColor.from_string(MUTED)
heading('Objetivo desta etapa')
para('Esta etapa dá continuidade às perguntas formuladas na Etapa 1 e compara os acidentes por localização, período e características da ocorrência. O foco é observar como varia a proporção de acidentes fatais entre grupos, sempre junto à quantidade de registros.')
para('O desfecho usado é acidente fatal = 1 quando a ocorrência registra pelo menos uma morte. As diferenças descritas são associações na base de 2025; não demonstram que um fator causou o acidente ou seu resultado.')
heading('1. Referência da análise')
add_table(['Indicador','Resultado'],[
('Acidentes registrados','72.529'),('Acidentes fatais','5.210 (7,18%)'),('Mortos','6.043'),('Feridos','83.550'),('Total de vítimas','89.593'),('Letalidade operacional','6,74% das vítimas')], [7.0,9.0], 9)
para('A proporção de acidentes fatais (acidentes fatais ÷ acidentes) difere da letalidade operacional (mortos ÷ vítimas). Nas comparações desta etapa, a referência principal é 7,18% de acidentes fatais.')
heading('2. Diferenças por localização')
para('Minas Gerais concentra o maior número de ocorrências, mas sua proporção fatal fica abaixo da média geral. Maranhão tem menos registros e uma proporção fatal observada bem mais alta; a diferença merece investigação, mas precisa ser interpretada junto à cobertura e à exposição ao tráfego.')
add_table(['UF','Acidentes','Proporção do total'],[
('Minas Gerais','9.570','13,19%'),('Santa Catarina','8.186','11,29%'),('Paraná','7.630','10,52%'),('Rio de Janeiro','6.428','8,86%')],[5.4,4.5,6.1],8.5)
add_table(['Comparação','Acidentes','Acidentes fatais'],[
('Maranhão','1.262','18,70%'),('Minas Gerais','9.570','6,76%'),('Base completa','72.529','7,18%')],[5.4,4.5,6.1],8.5)

# Page 2
page(); heading('3. Rodovias, regiões e distribuição semanal')
para('O ranking por volume e o ranking proporcional contam histórias diferentes. BR-101 e BR-116 concentram mais ocorrências, mas as maiores proporções fatais entre as BRs com pelo menos 500 registros aparecem em outras rodovias.')
para('Por macrorregião, Norte (11,12%) e Nordeste (10,46%) apresentam proporções acima da taxa geral. Sudeste (5,59%) e Sul (5,60%) ficam abaixo; juntos, Sudeste e Sul concentram 60,72% dos registros.')
heading('Volume nas principais rodovias',2)
add_table(['Rodovia','Acidentes','Proporção fatal'],[
('BR-101','13.014','5,24%'),('BR-116','11.021','5,79%'),('BR-40','3.502','5,14%')],[4.5,5.0,6.5],8.8)
heading('Maiores proporções entre BRs com pelo menos 500 registros',2)
add_table(['Rodovia','Proporção fatal'],[
('BR-222','18,24%'),('BR-10','17,00%'),('BR-316','14,72%')],[7.0,9.0],8.8)
para('O limite de 500 ocorrências reduz o peso de taxas calculadas sobre poucos acidentes, embora não elimine toda a incerteza. Uma taxa alta não significa automaticamente maior risco por quilômetro percorrido: a base não contém esse denominador.')
heading('Comparação entre dias da semana',2)
add_table(['Dia','Acidentes','Fatais','Proporção fatal'],[
('Sexta-feira','11.197','766','6,84%'),('Sábado','11.554','953','8,25%'),('Domingo','11.470','1.017','8,87%')],[4.0,4.0,3.5,5.0],8.5)
para('Sábado teve o maior volume entre os dias destacados; domingo teve a maior proporção fatal. Os dias úteis variaram de 6,36% a 6,85%, abaixo dos percentuais de sábado e domingo. O padrão descreve os registros, sem controlar o volume de tráfego por dia.')
heading('Leitura principal')
para('Volume e gravidade proporcional devem ser apresentados juntos. A rodovia ou o estado com mais ocorrências pode ter taxa fatal abaixo da média; recortes menores podem mostrar percentuais altos sem representar maior risco por exposição.')

# Page 3
page(); heading('4. Tipo e causa do acidente')
para('A comparação por tipo mostra diferenças expressivas na proporção de ocorrências fatais. Colisões traseiras lideram em volume entre os tipos exibidos, enquanto colisões frontais e atropelamentos de pedestres têm proporções fatais muito superiores à taxa geral.')
add_table(['Tipo de acidente','Acidentes','Fatais','Proporção fatal'],[
('Colisão traseira','14.360','619','4,31%'),('Saída de leito carroçável','10.209','605','5,93%'),('Colisão frontal','4.739','1.396','29,46%'),('Atropelamento de pedestre','3.057','902','29,51%')],[6.0,3.0,2.5,5.0],8.2)
para('A colisão frontal tem proporção fatal cerca de 6,8 vezes a da colisão traseira; atropelamentos de pedestres, cerca de 6,8 vezes também. A comparação é descritiva e não ajusta por velocidade, ocupação dos veículos, local ou exposição.')
heading('Causas com maiores proporções no recorte analisado',2)
para('Foram consideradas categorias com pelo menos 150 registros. As três proporções abaixo são altas, mas suas amostras são muito menores que a base total e exigem cautela, sobretudo no primeiro caso.')
add_table(['Causa registrada','Acidentes','Fatais','Proporção fatal'],[
('Suicídio (presumido)','190','106','55,79%'),('Pedestre andava na pista','606','250','41,25%'),('Entrada inopinada do pedestre','667','203','30,43%')],[6.0,3.0,2.5,5.0],8.2)
heading('Interpretação')
para('Os dados indicam que os tipos e circunstâncias registrados estão associados a perfis de gravidade diferentes. As hipóteses sobre energia do impacto, exposição de pedestres ou dinâmica do acidente precisam ser testadas com dados adicionais; as categorias de causa refletem a classificação feita no registro policial.')
heading('Cuidado com percentuais de categorias raras',2)
para('Uma proporção calculada em 190 ocorrências pode variar bastante com poucos registros. Por isso, o relatório de referência usa limiares mínimos e apresenta o número de acidentes junto ao percentual, sem tratar o ranking como uma conclusão definitiva.')

# Page 4
page(); heading('5. Fase do dia, clima e infraestrutura')
heading('Fase do dia e condição meteorológica',2)
add_table(['Variável','Grupo','Acidentes','Proporção fatal'],[
('Fase do dia','Amanhecer','3.447','11,20%'),('Fase do dia','Plena noite','24.781','10,18%'),('Fase do dia','Anoitecer','3.926','6,44%'),('Fase do dia','Pleno dia','40.375','5,07%'),('Condição do tempo','Nevoeiro/neblina','553','10,85%'),('Condição do tempo','Céu claro','46.375','7,37%')],[4.2,5.0,3.2,4.1],8.5)
para('Amanhecer e plena noite superam a proporção observada em pleno dia. Nevoeiro/neblina também apresenta taxa acima da média, mas reúne 553 ocorrências; céu claro concentra muito mais registros. Essas diferenças não isolam o efeito da luminosidade ou do clima.')
heading('Tipo de pista e uso do solo',2)
add_table(['Característica','Grupo','Acidentes','Proporção fatal'],[
('Tipo de pista','Simples','34.733','9,86%'),('Tipo de pista','Dupla','30.782','4,88%'),('Uso do solo','Não','41.444','9,11%'),('Uso do solo','Sim','31.085','4,62%')],[4.2,5.0,3.2,4.1],8.5)
para('A proporção fatal em pistas simples é aproximadamente o dobro da observada em pistas duplas. O uso do solo também apresenta diferença entre as categorias registradas; sem definição operacional adicional e controle de exposição, não se deve atribuir causalidade a esse campo.')
heading('6. Combinações de fatores')
add_table(['Combinação','Acidentes','Proporção fatal'],[
('Plena noite + nevoeiro/neblina','245','15,10%'),('Amanhecer + céu claro','2.010','11,99%'),('Amanhecer + nevoeiro/neblina','169','11,24%'),('Norte + amanhecer','200','23,50%'),('Nordeste + amanhecer','654','19,72%')],[7.1,4.0,5.4],8.4)
para('A combinação Norte + amanhecer apresenta a maior proporção entre as combinações destacadas, mas se baseia em 200 ocorrências. A taxa de 15,10% para plena noite + nevoeiro/neblina está 7,92 pontos percentuais acima da referência geral de 7,18%; associações combinadas ainda podem refletir diferenças de tráfego, via e composição dos acidentes.')

# Page 5
page(); heading('7. Síntese e limites da análise')
para('A Etapa 2 mostra três padrões consistentes na base: diferenças entre volume e proporção fatal; proporções mais altas em alguns tipos de acidente e períodos de menor luminosidade; e contrastes por região e infraestrutura viária. Esses padrões ajudam a priorizar perguntas para aprofundamento, mas não são medidas de risco individual nem explicações causais.')
heading('Principais achados')
bullet('Minas Gerais lidera o volume estadual, mas registra 6,76% de acidentes fatais, abaixo da taxa geral de 7,18%; Maranhão tem 18,70% em 1.262 ocorrências.')
bullet('BR-101 e BR-116 lideram em volume, enquanto BR-222, BR-10 e BR-316 têm maiores proporções entre as rodovias com ao menos 500 registros.')
bullet('Domingo (8,87%) e sábado (8,25%) superam a proporção observada nos dias úteis.')
bullet('Colisão frontal e atropelamento de pedestre ficam próximas de 29,5% de acidentes fatais; colisão traseira registra 4,31%.')
bullet('Pistas simples (9,86%) e períodos de amanhecer (11,20%) e plena noite (10,18%) apresentam proporções acima da taxa geral.')
heading('Limitações e cuidados')
add_table(['Limitação','Como afeta a interpretação'],[
('Cobertura','A base representa acidentes registrados pela PRF em rodovias federais em 2025, não todos os acidentes do Brasil.'),
('Exposição','Não há fluxo de veículos, quilometragem percorrida ou extensão de cada trecho para calcular taxas por exposição.'),
('Registro','Causa, clima e outras categorias dependem do registro da ocorrência; há valores ignorados e nulos residuais.'),
('Amostras pequenas','Percentuais de grupos menores são instáveis; leia sempre o denominador junto à proporção.'),
('Causalidade','Comparações e correlações são descritivas; não demonstram que uma condição causou um acidente fatal.')],[4.1,12.4],8.5)
heading('Próximos passos')
para('Para aprofundar a análise, recomenda-se cruzar os achados com dados de fluxo e extensão rodoviária, revisar a definição e a qualidade das categorias de causa e clima e comparar os padrões em períodos ou trechos mais detalhados. As hipóteses devem permanecer como questões a investigar até que existam dados adequados para testá-las.')
heading('Fonte e continuidade')
para('Fonte: dados abertos da Polícia Rodoviária Federal (PRF), acidentes de 2025; base analítica tratada do projeto, preparada na Unidade 3. A definição do desfecho, os limiares de volume e as tabelas desta etapa seguem o relatório analítico da EDA PRF 2025 desenvolvido no projeto.')
para('Esta entrega amplia a Etapa 1, que definiu o problema, a base e as perguntas iniciais. Nesta etapa, essas perguntas foram exploradas por comparações territoriais, temporais e bivariadas.')

# Metadata and save
props=doc.core_properties
props.title='Etapa 2 da análise exploratória de dados PRF 2025'
props.subject='Atividade 2 — Unidade 4 — Análise de acidentes da PRF'
props.author='Wilson A. Gomes'
props.keywords='EDA, PRF, acidentes, 2025, Aponti Academy'
doc.save(DOCX)
print(DOCX)

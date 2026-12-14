from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

OUT=Path(r'C:\Users\ultro\OneDrive\Documentos\GitHub\Atividades_Aponti\atividade_unidade_4_prf\entrega\outputs\atividade3')
DOCX=OUT/'Etapa_3_EDA_PRF_2025.docx'
PURPLE='5526A8'; GRAY='F4F5F7'; TEXT='252631'; MUTED='626775'; BORDER='D4D6DC'
doc=Document(); sec=doc.sections[0]
sec.page_width=Cm(21); sec.page_height=Cm(29.7)
sec.top_margin=Cm(1.7); sec.bottom_margin=Cm(1.65); sec.left_margin=Cm(1.85); sec.right_margin=Cm(1.85)
sec.header_distance=Cm(.7); sec.footer_distance=Cm(.75)
styles=doc.styles; normal=styles['Normal']; normal.font.name='Aptos'; normal.font.size=Pt(10); normal.font.color.rgb=RGBColor.from_string(TEXT); normal.paragraph_format.space_after=Pt(5); normal.paragraph_format.line_spacing=1.12
for name,size in [('Title',23),('Heading 1',15),('Heading 2',11.5)]:
    st=styles[name]; st.font.name='Aptos Display' if name in ('Title','Heading 1') else 'Aptos'; st.font.size=Pt(size); st.font.bold=True; st.font.color.rgb=RGBColor.from_string('000000'); st.paragraph_format.keep_with_next=True; st.paragraph_format.space_before=Pt(10 if name!='Title' else 0); st.paragraph_format.space_after=Pt(5)
tp=styles['Title']._element.pPr
if tp is not None:
    b=tp.find(qn('w:pBdr'))
    if b is not None: tp.remove(b)
h=sec.header.paragraphs[0]; h.alignment=WD_ALIGN_PARAGRAPH.LEFT; rr=h.add_run('APONTI ACADEMY  |  ANÁLISE DE DADOS'); rr.bold=True; rr.font.name='Aptos'; rr.font.size=Pt(8); rr.font.color.rgb=RGBColor.from_string(PURPLE)
f=sec.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER; rr=f.add_run('EDA PRF 2025  •  Etapa 3  |  Aponti Academy'); rr.font.name='Aptos'; rr.font.size=Pt(8); rr.font.color.rgb=RGBColor.from_string(MUTED)

def shade(c,color):
    pr=c._tc.get_or_add_tcPr(); e=pr.find(qn('w:shd'))
    if e is None: e=OxmlElement('w:shd'); pr.append(e)
    e.set(qn('w:fill'),color)
def margins(c,top=90,start=100,bottom=90,end=100):
    pr=c._tc.get_or_add_tcPr(); m=pr.first_child_found_in('w:tcMar')
    if m is None: m=OxmlElement('w:tcMar'); pr.append(m)
    for side,val in [('top',top),('start',start),('bottom',bottom),('end',end)]:
        el=m.find(qn('w:'+side))
        if el is None: el=OxmlElement('w:'+side); m.append(el)
        el.set(qn('w:w'),str(val)); el.set(qn('w:type'),'dxa')
def borders(t):
    pr=t._tbl.tblPr; b=pr.first_child_found_in('w:tblBorders')
    if b is None: b=OxmlElement('w:tblBorders'); pr.append(b)
    for side in ('top','left','bottom','right','insideH','insideV'):
        e=b.find(qn('w:'+side))
        if e is None: e=OxmlElement('w:'+side); b.append(e)
        e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'4'); e.set(qn('w:color'),BORDER)
def table(headers,rows,widths,font=8.6):
    t=doc.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False; borders(t)
    for c,w in zip(t.columns,widths): c.width=Cm(w)
    trpr=t.rows[0]._tr.get_or_add_trPr(); mark=OxmlElement('w:tblHeader'); mark.set(qn('w:val'),'true'); trpr.append(mark)
    for j,x in enumerate(headers):
        c=t.rows[0].cells[j]; c.text=str(x); c.width=Cm(widths[j]); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; shade(c,PURPLE); margins(c,100,100,100,100)
        for p in c.paragraphs:
            p.paragraph_format.space_after=Pt(0)
            for r in p.runs: r.bold=True; r.font.name='Aptos'; r.font.size=Pt(font); r.font.color.rgb=RGBColor(255,255,255)
    for i,row in enumerate(rows):
        cells=t.add_row().cells
        for j,x in enumerate(row):
            c=cells[j]; c.text=str(x); c.width=Cm(widths[j]); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; margins(c)
            if i%2: shade(c,GRAY)
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.0
                for r in p.runs: r.font.name='Aptos'; r.font.size=Pt(font); r.font.color.rgb=RGBColor.from_string(TEXT)
    sp=doc.add_paragraph(); sp.paragraph_format.space_before=Pt(0); sp.paragraph_format.space_after=Pt(1); sp.paragraph_format.line_spacing=Pt(2)
    return t
def para(text): return doc.add_paragraph(text)
def finding(title,evidence,hypothesis,limit):
    doc.add_heading(title,level=2)
    p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(4)
    for label,content in [('Evidência: ',evidence),('Hipótese a investigar: ',hypothesis),('Limite: ',limit)]:
        r=p.add_run(label); r.bold=True
        p.add_run(content+'  ')
def page(): doc.add_page_break()

# Page 1
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(5); r=p.add_run('ETAPA 3  |  ATIVIDADE 3 — UNIDADE 4'); r.bold=True; r.font.size=Pt(9); r.font.color.rgb=RGBColor.from_string(PURPLE)
p=doc.add_paragraph(style='Title'); p.add_run('Síntese interpretativa da EDA')
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(8); r=p.add_run('Acidentes em rodovias federais brasileiras em 2025'); r.font.size=Pt(15); r.font.color.rgb=RGBColor.from_string(PURPLE)
p=doc.add_paragraph(); p.paragraph_format.space_after=Pt(10); r=p.add_run('Professor: Danilo Cavalcanti  |  Aluno: Wilson A. Gomes'); r.font.size=Pt(9); r.font.color.rgb=RGBColor.from_string(MUTED)
doc.add_heading('Objetivo desta etapa',level=1)
para('A Etapa 3 integra os resultados das etapas anteriores, interpreta as correlações e transforma os padrões observados em hipóteses que podem ser investigadas com dados adicionais. O desfecho continua sendo acidente fatal, definido como ocorrência com pelo menos uma morte.')
para('A base contém 72.529 acidentes registrados em rodovias federais em 2025; 5.210 (7,18%) tiveram ao menos uma morte. Foram registradas 6.043 mortes e 89.593 vítimas. Esses totais descrevem os registros disponíveis, não a probabilidade de um acidente por veículo ou por quilômetro percorrido.')
doc.add_heading('1. O que mostram as correlações',level=1)
para('A correlação de Pearson resume a associação linear entre duas variáveis numéricas. Ela não indica direção causal e deve ser interpretada considerando como cada variável foi construída.')
table(['Par de variáveis','Correlação (r)','Leitura correta'],[
('Acidente fatal × mortos','0,884','Alta por construção: o alvo é definido pela existência de mortes.'),
('Feridos × total de vítimas','0,958','Alta porque o total de vítimas inclui feridos leves e graves.'),
('Acidente fatal × pessoas','0,11','Associação linear fraca neste conjunto.'),
('Acidente fatal × veículos','0,13','Associação linear fraca neste conjunto.')],[5.2,2.7,9.0],8.5)
para('As correlações altas entre o alvo e mortos, e entre feridos e total de vítimas, não representam descobertas independentes: decorrem em parte das definições e componentes das variáveis. A análise não deve usar essas relações como prova de causalidade ou como evidência isolada de capacidade preditiva.')
doc.add_heading('Síntese inicial',level=2)
para('Os resultados mais úteis para orientar novas perguntas são as diferenças entre volume e proporção fatal e os contrastes por tipo de acidente, pista, período e localização. O passo seguinte é verificar se esses contrastes persistem quando se considera a exposição ao tráfego e a composição de cada grupo.')

# Page 2
page(); doc.add_heading('2. Achados e hipóteses por território e período',level=1)
para('Cada hipótese abaixo é uma explicação possível a testar, não uma conclusão produzida pela EDA. As limitações indicam quais informações seriam necessárias para fazer uma comparação mais justa.')
finding('Diferença entre estados','Minas Gerais teve 9.570 ocorrências e 6,76% fatais; Maranhão teve 1.262 ocorrências e 18,70% fatais. A referência geral é 7,18%.','As diferenças podem refletir composição do tráfego, trechos rodoviários, infraestrutura, atendimento ou forma de registro.','Sem fluxo de veículos, extensão dos trechos e controles de composição, a comparação é apenas descritiva.')
finding('Volume e proporção nas rodovias','BR-101 (13.014) e BR-116 (11.021) lideraram o volume exibido, com 5,24% e 5,79% fatais. Entre BRs com pelo menos 500 ocorrências, BR-222 teve 18,24%, BR-10 17,00% e BR-316 14,72%.','O perfil dos trechos, a geometria, a velocidade e a exposição podem diferir entre rodovias.','Os dados não incluem veículos-quilômetro ou volume de tráfego por trecho; taxas em grupos menores também têm maior incerteza.')
finding('Fim de semana','Domingo apresentou 8,87% fatais (1.017 em 11.470) e sábado 8,25% (953 em 11.554); nos dias úteis, os percentuais variaram de 6,36% a 6,85%.','O padrão pode acompanhar diferenças nos horários, destinos e composição das viagens realizadas no fim de semana.','Sem contagem de tráfego por dia e horário, não é possível distinguir maior exposição de maior proporção fatal por ocorrência.')
finding('Luminosidade e clima','A proporção fatal foi 11,20% ao amanhecer, 10,18% à noite e 5,07% em pleno dia. Nevoeiro/neblina registrou 10,85% em 553 acidentes.','Visibilidade, iluminação e fadiga podem estar relacionadas à gravidade observada.','A base não mede a exposição horária e a categoria de clima depende do registro da ocorrência.')

# Page 3
page(); doc.add_heading('3. Achados por tipo, infraestrutura e combinações',level=1)
finding('Tipo de acidente','Atropelamento de pedestre: 29,51% fatais (902 em 3.057); colisão frontal: 29,46% (1.396 em 4.739); colisão traseira: 4,31% (619 em 14.360).','Energia de impacto e presença de usuários vulneráveis podem contribuir para diferenças de gravidade.','Não há controle suficiente de velocidade, ocupação, equipamentos de segurança ou exposição de pedestres.')
finding('Tipo de pista','Pistas simples tiveram 9,86% fatais (34.733 ocorrências); pistas duplas, 4,88% (30.782).','Separação de fluxos, oportunidades de ultrapassagem e desenho do trecho são aspectos a investigar.','A base não controla extensão, fluxo, geometria ou limite de velocidade de cada segmento.')
finding('Combinação de condições','Plena noite + nevoeiro/neblina registrou 15,10% fatais em 245 acidentes. Norte + amanhecer registrou 23,50% em 200; Nordeste + amanhecer, 19,72% em 654.','Condições simultâneas podem ajudar a localizar contextos prioritários para análise mais detalhada.','Os recortes têm tamanhos diferentes; percentuais de amostras pequenas oscilam mais e podem refletir outros fatores.')
doc.add_heading('4. Como verificar as hipóteses',level=1)
table(['Informação adicional','Uso na análise','Pergunta que ajuda a responder'],[
('Fluxo por trecho, dia e hora; extensão em km','Construir denominadores de exposição e comparar segmentos equivalentes.','A diferença permanece quando se considera quanto tráfego percorreu cada trecho?'),
('Geometria, tipo de pista, iluminação e velocidade regulamentada','Estratificar os resultados por características da via e do horário.','Quais características acompanham as maiores proporções após separar os contextos?'),
('Tipo de veículo, ocupantes e equipamentos de segurança','Descrever a composição dos acidentes e comparar grupos semelhantes.','As diferenças por tipo de acidente permanecem em grupos comparáveis?'),
('Revisão das categorias de causa, clima e campos ausentes','Medir consistência dos registros e avaliar categorias “ignorado”.','Os padrões se mantêm após revisão e tratamento documentado dos registros?')],[5.1,5.7,6.1],7.8)
para('Em todas as comparações, apresentar o número de ocorrências e o denominador junto à proporção. Para categorias raras, informar a incerteza e evitar rankings conclusivos. Se houver dados adequados de exposição e qualidade, as hipóteses poderão ser avaliadas com modelos estatísticos compatíveis com a estrutura dos dados.')

# Page 4
page(); doc.add_heading('5. Conclusão e continuidade',level=1)
para('A EDA indica que a frequência de acidentes e a proporção de ocorrências fatais não variam da mesma forma. Colisões traseiras e rodovias de maior volume não são, necessariamente, os grupos com maior proporção fatal. Os contrastes por tipo de acidente, pista, região e período ajudam a selecionar perguntas para uma investigação mais específica.')
para('As correlações também exigem cuidado: algumas são fortes porque as variáveis compartilham componentes por definição. Por isso, a relação entre acidente fatal e mortos não deve ser tratada como explicação independente, e a associação entre feridos e total de vítimas é parcialmente matemática.')
doc.add_heading('Prioridades para a próxima etapa',level=1)
for text in [
'Obter dados de exposição ao tráfego por trecho e período antes de chamar uma proporção de “risco”.',
'Comparar grupos com características semelhantes de rodovia, horário e composição dos veículos.',
'Revisar dados ignorados e ausentes e manter o denominador visível em todas as taxas.',
'Registrar as hipóteses antes de testá-las e separar claramente descrição, associação e causalidade.'
]:
    p=doc.add_paragraph(style='List Bullet'); p.paragraph_format.left_indent=Cm(.55); p.paragraph_format.first_line_indent=Cm(-.25); p.paragraph_format.space_after=Pt(4); p.add_run(text)
doc.add_heading('Limitações gerais',level=1)
table(['Limitação','Consequência'],[
('Cobertura','São acidentes registrados pela PRF em rodovias federais em 2025, não todos os acidentes no Brasil.'),
('Exposição não observada','Sem fluxo ou distância percorrida, não se calculam taxas por veículo ou por quilômetro.'),
('Qualidade dos registros','Causa, clima e outros campos podem conter valores ignorados, ausentes ou sujeitos à classificação.'),
('Natureza descritiva','Diferenças, percentuais e correlações não demonstram causalidade.')],[4.3,12.3],8.3)
doc.add_heading('Fonte e continuidade',level=1)
para('Fonte: dados abertos da Polícia Rodoviária Federal (PRF), ano de 2025; base analítica tratada do projeto. Esta etapa encerra a síntese interpretativa da EDA iniciada nas Atividades 1 e 2 da Unidade 4. As conclusões permanecem condicionadas às limitações da base e podem ser revistas com dados adicionais.')

props=doc.core_properties; props.title='Etapa 3 da análise exploratória de dados PRF 2025'; props.subject='Atividade 3 — Unidade 4 — Síntese da EDA'; props.author='Wilson A. Gomes'; props.keywords='EDA, PRF, acidentes, correlação, hipóteses, 2025'
doc.save(DOCX); print(DOCX)

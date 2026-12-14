from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
OUT=Path(r'C:\Users\ultro\OneDrive\Documentos\GitHub\Atividades_Aponti\atividade_unidade_5_prf\entrega')
PURPLE='5526A8';INK='202433';MUTED='596273'
D=Document();s=D.sections[0];s.page_width=Inches(8.27);s.page_height=Inches(11.69);s.top_margin=Inches(.64);s.bottom_margin=Inches(.6);s.left_margin=Inches(.7);s.right_margin=Inches(.7)
N=D.styles['Normal'];N.font.name='Aptos';N.font.size=Pt(9.2);N.font.color.rgb=RGBColor.from_string(INK);N.paragraph_format.space_after=Pt(4)
for z in ['Title','Heading 1','Heading 2']:D.styles[z].font.name='Aptos Display'
D.styles['Title'].font.size=Pt(25);D.styles['Title'].font.color.rgb=RGBColor.from_string(INK);D.styles['Heading 1'].font.size=Pt(16);D.styles['Heading 1'].font.color.rgb=RGBColor.from_string(PURPLE);D.styles['Heading 2'].font.size=Pt(11);D.styles['Heading 2'].font.color.rgb=RGBColor.from_string(INK)
h=s.header.paragraphs[0];h.alignment=WD_ALIGN_PARAGRAPH.RIGHT;r=h.add_run('APONTI ACADEMY  |  ANÁLISE DE DADOS');r.bold=True;r.font.size=Pt(8);r.font.color.rgb=RGBColor.from_string(PURPLE)
f=s.footer.paragraphs[0];f.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=f.add_run('RELATÓRIO PRF 2025  •  ETAPA 5  |  UNIDADE 5');r.font.size=Pt(8);r.font.color.rgb=RGBColor.from_string(MUTED)
def shade(c,color):
 pr=c._tc.get_or_add_tcPr();e=OxmlElement('w:shd');e.set(qn('w:fill'),color);pr.append(e)
def para(t=''):return D.add_paragraph(t)
def table(head,rows,widths,fs=7.6):
 t=D.add_table(rows=1,cols=len(head));t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 for col,w in zip(t.columns,widths):col.width=Inches(w)
 for i,x in enumerate(head):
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
    p.paragraph_format.space_after=Pt(0);p.paragraph_format.space_before=Pt(0)
    for r in p.runs:r.font.size=Pt(fs)
 return t
# page 1
p=D.add_paragraph();r=p.add_run('ETAPA 5  |  ATIVIDADE 5 — UNIDADE 5');r.bold=True;r.font.size=Pt(9);r.font.color.rgb=RGBColor.from_string(PURPLE)
p=D.add_paragraph(style='Title');p.add_run('Síntese final e recomendações')
p=D.add_paragraph();r=p.add_run('Relatório de análise de acidentes em rodovias federais — PRF 2025');r.font.size=Pt(15);r.font.color.rgb=RGBColor.from_string(PURPLE)
para('Professor: Danilo Cavalcanti  |  Aluno: Wilson A. Gomes')
D.add_heading('7. Síntese dos achados',level=1)
para('A análise exploratória dos 72.529 registros da PRF em 2025 identificou contrastes entre frequência e proporção de acidentes fatais. Foram 5.210 ocorrências fatais (7,18%), 6.043 mortes e 89.593 vítimas computadas. Os achados abaixo orientam perguntas de investigação; não identificam causas comprovadas.')
rows=[
 ['Tipo do acidente','Colisão frontal: 1.396 fatais em 4.739 (29,46%); atropelamento de pedestre: 902/3.057 (29,51%). Colisão traseira: 619/14.360 (4,31%).','Priorizar diagnóstico por trecho para colisões frontais e atropelamentos, comparando infraestrutura, velocidade e presença de usuários vulneráveis.','Sem dados completos de fluxo, velocidade e ocupação, não se explica a diferença nem se mede risco por viagem.'],
 ['Pista e período','Pista simples: 3.424/34.733 (9,86%); pista dupla: 1.501/30.782 (4,88%). Amanhecer: 386/3.447 (11,20%); plena noite: 2.522/24.781 (10,18%); pleno dia: 2.049/40.375 (5,07%).','Investigar segmentos simples com maior número e proporção fatal; avaliar iluminação, sinalização e condições de operação em períodos de baixa luminosidade.','A base não controla exposição, geometria, velocidade ou composição de tráfego.'],
 ['Tempo e clima','Domingo: 1.017/11.470 (8,87%); sábado: 953/11.554 (8,25%). Plena noite + nevoeiro/neblina: 37/245 (15,10%).','Usar os recortes como sinalizadores para auditoria local e planejamento de observação operacional, com comparação por período e local equivalentes.','A combinação de nevoeiro tem menos registros; a proporção pode oscilar e não prova efeito climático.'],
 ['Território','MG liderou em volume de fatais: 647/9.570 (6,76%). MA teve 236/1.262 (18,70%).','Combinar volume absoluto e proporção ao selecionar UFs, BRs e trechos para análise detalhada.','Extensão, fluxo e composição das rodovias variam; diferenças estaduais não são comparações ajustadas.'],
 ['Correlação','Fatal × mortos: r=0,884; feridos × total de vítimas: r=0,958. Fatal × pessoas: r=0,106; fatal × veículos: r=0,126.','Manter análise exploratória separada de modelagem; definir variáveis e evitar usar componentes do desfecho como preditores.','As duas correlações altas decorrem em parte da definição/contagem compartilhada das variáveis.']]
table(['Tema','Evidência nos registros','Hipótese / uso para investigação','Limite'],rows,[1.0,2.05,2.0,1.7],7.1)
para('Conclusão executiva: direcionar a próxima investigação aos locais e grupos em que coexistem número relevante de ocorrências e proporção fatal acima da referência, sem transformar os rankings descritivos em medidas de risco ajustado.')
# page2
D.add_page_break();D.add_heading('8. Recomendações e plano de validação',level=1)
para('As ações propostas são hipóteses operacionais para validação conjunta pela PRF e pelos gestores viários. A priorização final deve considerar fluxo, extensão e características comparáveis dos trechos.')
rows=[
 ['1. Diagnóstico de trechos','Selecionar segmentos com volume expressivo de acidentes fatais e proporção elevada, priorizando colisões frontais, atropelamentos de pedestres e pista simples. Realizar vistoria operacional e de engenharia antes de definir intervenção.','Acidentes, fatais, percentual fatal, tipo de acidente e pista por trecho; registrar denominador e período.'],
 ['2. Observação por horário e clima','Avaliar, em piloto local, patrulhamento, sinalização e visibilidade nos horários de amanhecer/noite e em trechos com nevoeiro recorrente. Comparar períodos e locais equivalentes.','Exposição ao tráfego, clima verificado, iluminação, velocidade, volume de fiscalização e resultados antes/depois.'],
 ['3. Plano para usuários vulneráveis','Investigar pontos de atropelamento e colisões frontais; escolher medidas específicas após identificar contexto (travessia, acostamento, acesso, velocidade, infraestrutura).','Localização georreferenciada, fluxo de pedestres, projeto da via, ocupação/veículos e ações implementadas.'],
 ['4. Qualidade e denominadores','Completar dados de volume de tráfego, quilometragem/trecho, velocidade e características viárias; revisar categorias ausentes/ignoradas e documentar definições.','Indicadores de acidentes por exposição, cobertura e completude dos campos, com intervalos de incerteza para grupos pequenos.']]
table(['Frente','Ação sugerida','Dados e acompanhamento necessários'],rows,[1.35,3.0,2.35],7.6)
D.add_heading('Limitações e interpretação',level=2)
for lead,text in [
 ('Cobertura. ','A base inclui acidentes registrados pela PRF em rodovias federais durante 2025; não cobre todos os acidentes de trânsito no Brasil.'),
 ('Exposição. ','Sem fluxo de veículos ou distância percorrida, percentuais por grupo não medem risco por veículo, viagem ou quilômetro.'),
 ('Causalidade. ','Diferenças, cruzamentos e correlações não provam que uma condição causou o acidente ou sua gravidade.'),
 ('Estabilidade. ','Percentuais de grupos pequenos são instáveis; rankings devem mostrar numerador, denominador e critério mínimo.'),
 ('Definições. ','“Acidente fatal” significa ao menos uma morte; número de mortes e número de acidentes fatais são medidas distintas. Total de vítimas soma mortos e feridos leves/graves.')]:
 p=D.add_paragraph(style='List Bullet');r=p.add_run(lead);r.bold=True;p.add_run(text)
D.add_heading('Encerramento',level=2)
para('As cinco etapas estabeleceram o escopo, os indicadores, as distribuições, os cruzamentos, as correlações e uma agenda inicial de validação. A EDA orienta onde investigar em seguida; decisões sobre recursos ou intervenções devem ser tomadas após análise de exposição, inspeção dos trechos e avaliação dos resultados de pilotos.')
para('Fonte: dados abertos da Polícia Rodoviária Federal (PRF), acidentes registrados em 2025; base analítica tratada do projeto. Indicadores e definições foram mantidos consistentes com as etapas anteriores do relatório.')
props=D.core_properties;props.title='Etapa 5 — Síntese final e recomendações PRF 2025';props.author='Wilson A. Gomes';props.subject='Atividade 5 — Unidade 5'
out=OUT/'Etapa_5_Relatorio_PRF_2025.docx';D.save(out);print(out)

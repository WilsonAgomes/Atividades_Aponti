"""Gera o projeto Power BI da Atividade 2 / Unidade 6 e valida sua fonte."""
from pathlib import Path
import json, shutil, hashlib, uuid
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT.parent/'atividade_unidade_3_prf/dados_tratados/base_analitica_prf_2025.csv'
DATA = ROOT/'dados/base_analitica_prf_2025.csv'
PROJECT = ROOT/'projeto'
MODEL = PROJECT/'PRF2025.SemanticModel'
REPORT = PROJECT/'PRF2025.Report'
for p in [DATA.parent, MODEL/'definition/tables', REPORT/'definition/pages/Modelo', ROOT/'validacao', ROOT/'entrega']:
    p.mkdir(parents=True,exist_ok=True)
shutil.copy2(SOURCE,DATA)
df=pd.read_csv(DATA,sep=';',encoding='utf-8-sig')
assert len(df)==df.id.nunique(), 'ID repetido'
assert not df.duplicated().any()
dates=pd.to_datetime(df.data_inversa,format='%Y-%m-%d',errors='raise')
assert set(dates.dt.year)=={2025}
assert (df.total_vitimas==df.mortos+df.feridos_leves+df.feridos_graves).all()
assert (df.feridos==df.feridos_leves+df.feridos_graves).all()
assert (df.acidente_fatal==(df.mortos>0).astype(int)).all()
assert pd.to_datetime(df.horario,format='%H:%M:%S',errors='raise').notna().all()
nulls={k:int(v) for k,v in df.isna().sum().items() if v}
df[['regional','delegacia','uop']]=df[['regional','delegacia','uop']].fillna('NÃO INFORMADO')
df=df.rename(columns={'condicao_metereologica':'condicao_meteorologica','data_inversa':'data'})

DIMS=[('DimCausa','id_causa',['causa_acidente']),
      ('DimTipoAcidente','id_tipo_acidente',['tipo_acidente','classificacao_acidente']),
      ('DimVia','id_via',['tipo_pista','tracado_via','sentido_via']),
      ('DimContexto','id_contexto',['fase_dia','condicao_meteorologica']),
      ('DimLocalidade','id_localidade',['uf','municipio','br','br_formatada','km','latitude','longitude','uso_solo','regional','delegacia','uop'])]
ints=['id','br','pessoas','mortos','feridos_leves','feridos_graves','ilesos','ignorados','feridos','veiculos','ano','mes','trimestre','dia_semana_num','fim_de_semana','hora','acidente_fatal','total_vitimas','acidente_grave','indice_gravidade']
nums=['km','latitude','longitude']
def save(p,s):p.write_text(s,encoding='utf-8')
def js(p,o):save(p,json.dumps(o,ensure_ascii=False,indent=2))
def mcols(fields):return '{'+', '.join('"'+f+'"' for f in fields)+'}'
def mtypes(fields):return '{'+', '.join('{"'+f+'", '+('Int64.Type' if f in ints else 'type number' if f in nums else 'type date' if f=='data_inversa' else 'type time' if f=='horario' else 'type text')+'}' for f in fields)+'}'
types=mtypes(pd.read_csv(DATA,sep=';',nrows=0).columns)
expression=f'''expression CaminhoCSV = "{DATA}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]
\tannotation PBI_ResultType = Text

expression BaseAnalitica =
\t\tlet
\t\t    Fonte = Csv.Document(File.Contents(CaminhoCSV), [Delimiter=";", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t    Cabecalhos = Table.PromoteHeaders(Fonte, [PromoteAllScalars=true]),
\t\t    Vazios = Table.TransformColumns(Cabecalhos, List.Transform({{"regional", "delegacia", "uop"}}, (c) => {{c, each if _ = null or Text.Trim(_) = "" then "NÃO INFORMADO" else _, type text}})),
\t\t    Tipos = Table.TransformColumnTypes(Vazios, {types}, "en-US"),
\t\t    Nomes = Table.RenameColumns(Tipos, {{{{"data_inversa", "data"}}, {{"condicao_metereologica", "condicao_meteorologica"}}}})
\t\tin
\t\t    Nomes
\tannotation PBI_ResultType = Table
'''

def table(name,fields,source,hidden=None,sorts=None,measures=''):
    out=f'table {name}\n\tlineageTag: {uuid.uuid4()}\n'+measures
    for f,typ,agg in fields:
        out+=f'\n\tcolumn {f}\n\t\tdataType: {typ}\n\t\tlineageTag: {uuid.uuid4()}\n'
        if hidden and f in hidden:out+='\t\tisHidden\n'
        if typ=='dateTime':out+='\t\tformatString: '+('HH:mm:ss' if f=='horario' else 'dd/mm/yyyy')+'\n'
        if typ=='int64' and agg=='sum':out+='\t\tformatString: #,0\n'
        if sorts and f in sorts:out+=f'\t\tsortByColumn: {sorts[f]}\n'
        out+=f'\t\tsummarizeBy: {agg}\n\t\tsourceColumn: {f}\n'
    out+=f'\n\tpartition {name} = m\n\t\tmode: import\n\t\tsource =\n'+''.join('\t\t\t'+line+'\n' for line in source.splitlines())
    save(MODEL/'definition/tables'/f'{name}.tmdl',out)

stats={'fonte':str(SOURCE),'sha256':hashlib.sha256(DATA.read_bytes()).hexdigest(),'linhas':len(df),'ids_distintos':int(df.id.nunique()),'duplicatas_exatas':int(df.duplicated().sum()),'data_min':str(dates.min().date()),'data_max':str(dates.max().date()),'nulos_originais':nulls,'totais':{c:int(df[c].sum()) for c in ['pessoas','mortos','feridos_leves','feridos_graves','feridos','ilesos','ignorados','veiculos','total_vitimas','acidente_fatal']},'dimensoes':{}}
merged=df.copy()
for name,key,fields in DIMS:
    q='q'+name
    expression+=f'''\nexpression {q} =
\t\tlet
\t\t    Selecionadas = Table.SelectColumns(BaseAnalitica, {mcols(fields)}),
\t\t    Unicas = Table.Distinct(Selecionadas),
\t\t    Chave = Table.AddIndexColumn(Unicas, "{key}", 1, 1, Int64.Type)
\t\tin
\t\t    Table.Buffer(Chave)
\tannotation PBI_ResultType = Table
'''
    table(name,[(key,'int64','none')]+[(f,'int64' if f in ints else 'double' if f in nums else 'string','none') for f in fields],q,hidden=[key])
    dim=df[fields].drop_duplicates().copy(); dim[key]=range(1,len(dim)+1)
    merged=merged.merge(dim,on=fields,how='left',validate='many_to_one')
    assert len(merged)==len(df) and merged[key].notna().all()
    stats['dimensoes'][name]=len(dim)

date_source='''let
    Datas = List.Dates(#date(2025, 1, 1), 365, #duration(1,0,0,0)),
    T = Table.FromList(Datas, Splitter.SplitByNothing(), {"data"}),
    Tipos = Table.TransformColumnTypes(T, {{"data", type date}}),
    Ano = Table.AddColumn(Tipos, "ano", each Date.Year([data]), Int64.Type),
    MesN = Table.AddColumn(Ano, "mes_num", each Date.Month([data]), Int64.Type),
    Mes = Table.AddColumn(MesN, "mes", each Date.MonthName([data], "pt-BR"), type text),
    Trimestre = Table.AddColumn(Mes, "trimestre", each Date.QuarterOfYear([data]), Int64.Type),
    DiaN = Table.AddColumn(Trimestre, "dia_semana_num", each Date.DayOfWeek([data], Day.Monday)+1, Int64.Type),
    Dia = Table.AddColumn(DiaN, "dia_semana", each Date.DayOfWeekName([data], "pt-BR"), type text),
    FimSemana = Table.AddColumn(Dia, "fim_de_semana", each if [dia_semana_num]>=6 then 1 else 0, Int64.Type)
in
    FimSemana'''
table('DimData',[(f,'dateTime' if f=='data' else 'string' if f in ['mes','dia_semana'] else 'int64','none') for f in ['data','ano','mes_num','mes','trimestre','dia_semana_num','dia_semana','fim_de_semana']],date_source,hidden=['mes_num','dia_semana_num'],sorts={'mes':'mes_num','dia_semana':'dia_semana_num'})
stats['dimensoes']['DimData']=365
factfields=['id','data','horario','hora','turno','faixa_horaria']+[key for name,key,fields in DIMS]+['pessoas','mortos','feridos_leves','feridos_graves','ilesos','ignorados','feridos','veiculos','acidente_fatal','acidente_grave','total_vitimas','indice_gravidade']
ms=''
for title,dax,fmt in [('Total Acidentes','COUNTROWS(FatoAcidentes)','#,0'),('Total Mortos','SUM(FatoAcidentes[mortos])','#,0'),('Total Feridos','SUM(FatoAcidentes[feridos])','#,0'),('Total Vitimas','SUM(FatoAcidentes[total_vitimas])','#,0'),('Acidentes Fatais','SUM(FatoAcidentes[acidente_fatal])','#,0'),('Taxa Acidentes Fatais','DIVIDE([Acidentes Fatais], [Total Acidentes])','0.00%'),('Letalidade Vitimas','DIVIDE([Total Mortos], [Total Vitimas])','0.00%')]:
    ms+=f"\n\tmeasure '{title}' = {dax}\n\t\tformatString: {fmt}\n"
factsrc='let\n    Base = BaseAnalitica,\n'; prev='Base'
for i,(name,key,fields) in enumerate(DIMS):
    factsrc+=f'    J{i} = Table.NestedJoin({prev}, {mcols(fields)}, q{name}, {mcols(fields)}, "dim", JoinKind.LeftOuter),\n    E{i} = Table.ExpandTableColumn(J{i}, "dim", {{"{key}"}}),\n';prev=f'E{i}'
factsrc+=f'    Selecionadas = Table.SelectColumns({prev}, {mcols(factfields)})\nin\n    Selecionadas'
table('FatoAcidentes',[(f,'dateTime' if f in ['data','horario'] else 'string' if f in ['turno','faixa_horaria'] else 'int64','sum' if f in ['pessoas','mortos','feridos_leves','feridos_graves','ilesos','ignorados','feridos','veiculos','total_vitimas','acidente_fatal','acidente_grave'] else 'none') for f in factfields],factsrc,hidden=[k for n,k,f in DIMS],measures=ms)
save(MODEL/'definition/expressions.tmdl',expression)
names=['FatoAcidentes','DimData']+[d[0] for d in DIMS]
save(MODEL/'definition/model.tmdl','model Model\n\tculture: pt-BR\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: pt-BR\n\nannotation __PBI_TimeIntelligenceEnabled = 0\n\n'+'\n'.join('ref table '+n for n in names)+'\n')
save(MODEL/'definition/database.tmdl','database\n\tcompatibilityLevel: 1600\n')
rels=''
for name,key,fields in [('DimData','data',[])]+DIMS:
    rels+=f'\nrelationship {uuid.uuid4()}\n\tfromColumn: FatoAcidentes.{key}\n\ttoColumn: {name}.{key}\n\tcrossFilteringBehavior: oneDirection\n'
save(MODEL/'definition/relationships.tmdl',rels)
js(MODEL/'definition.pbism',{'version':'4.2','settings':{}})
positions={'FatoAcidentes':(420,280,280,500),'DimData':(420,0,280,250),'DimCausa':(40,0,280,150),'DimTipoAcidente':(800,0,280,190),'DimVia':(800,320,280,220),'DimContexto':(800,650,280,180),'DimLocalidade':(40,330,280,430)}
js(MODEL/'diagramLayout.json',{'version':'1.1.0','diagrams':[{'ordinal':0,'name':'Modelo estrela — PRF 2025','scrollPosition':{'x':0,'y':0},'nodes':[{'location':{'x':x,'y':y},'nodeIndex':n,'size':{'width':w,'height':h},'zIndex':0} for n,(x,y,w,h) in positions.items()],'zoomValue':65}]})
js(REPORT/'definition.pbir',{'version':'4.0','datasetReference':{'byPath':{'path':'../PRF2025.SemanticModel'}}})
js(REPORT/'definition/version.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json','version':'2.0.0'})
js(REPORT/'definition/report.json',json.loads((ROOT/'report_template.json').read_text(encoding='utf-8-sig')))
js(REPORT/'definition/pages/pages.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json','pageOrder':['Modelo'],'activePageName':'Modelo'})
js(REPORT/'definition/pages/Modelo/page.json',{'$schema':'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json','name':'Modelo','displayName':'Modelo de dados','displayOption':'FitToPage','height':720,'width':1280})
js(PROJECT/'Atividade_2_Unidade_6_PRF_2025.pbip',{'version':'1.0','artifacts':[{'report':{'path':'PRF2025.Report'}}],'settings':{'enableAutoRecovery':True}})
stats['validacoes']={'tipos_datas_horarios':'OK','ids_unicos':'OK','feridos_igual_leves_mais_graves':'OK','total_vitimas':'OK','acidente_fatal':'OK','joins_muitos_para_um_sem_perda_ou_multiplicacao':'OK'}
js(ROOT/'validacao/validacao_python.json',stats)
pd.DataFrame([{'indicador':k,'python':v} for k,v in {'Total Acidentes':len(df),**stats['totais']}.items()]).to_csv(ROOT/'validacao/totais_python.csv',sep=';',index=False,encoding='utf-8-sig')
print(json.dumps(stats,ensure_ascii=False,indent=2))

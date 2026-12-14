const fs = require('fs');
const path = require('path');
const root=process.argv[2];
const model=path.join(root,'ativida_apont_Danilo.SemanticModel');
const definition=path.join(model,'definition');
fs.mkdirSync(path.join(definition,'tables'),{recursive:true});
const csv=path.resolve(root,'..','dados_prf_2025.csv').replace(/"/g,'""');
const m=`let
    Arquivo = Csv.Document(File.Contents("${csv}"), [Delimiter=";", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Cabecalhos = Table.PromoteHeaders(Arquivo, [PromoteAllScalars=true]),
    Selecionadas = Table.SelectColumns(Cabecalhos, {"data_inversa", "dia_semana", "uf", "regional", "br_formatada", "tipo_acidente", "causa_acidente", "fase_dia", "condicao_metereologica", "tipo_pista", "mes", "mortos", "feridos", "total_vitimas", "acidente_fatal", "fim_de_semana"}),
    Tipos = Table.TransformColumnTypes(Selecionadas, {{"dia_semana", type text}, {"uf", type text}, {"regional", type text}, {"br_formatada", type text}, {"tipo_acidente", type text}, {"causa_acidente", type text}, {"fase_dia", type text}, {"condicao_metereologica", type text}, {"tipo_pista", type text}, {"mes", Int64.Type}, {"mortos", Int64.Type}, {"feridos", Int64.Type}, {"total_vitimas", Int64.Type}, {"acidente_fatal", Int64.Type}, {"fim_de_semana", Int64.Type}}),
    Data = Table.AddColumn(Tipos, "Data", each Date.FromText([data_inversa], [Format="yyyy-MM-dd", Culture="en-US"]), type date),
    SemDataOriginal = Table.RemoveColumns(Data, {"data_inversa"}),
    Renomeadas = Table.RenameColumns(SemDataOriginal, {{"dia_semana", "Dia da semana"}, {"uf", "UF"}, {"regional", "Regional"}, {"br_formatada", "BR"}, {"tipo_acidente", "Tipo de acidente"}, {"causa_acidente", "Causa do acidente"}, {"fase_dia", "Fase do dia"}, {"condicao_metereologica", "Condição meteorológica"}, {"tipo_pista", "Tipo de pista"}, {"mes", "Mês"}, {"mortos", "Mortos"}, {"feridos", "Feridos"}, {"total_vitimas", "Total de vítimas"}, {"acidente_fatal", "Acidente fatal"}, {"fim_de_semana", "Fim de semana"}})
in
    Renomeadas`;
const columns=[
 ['Data','dateTime','Data','dd/mm/yyyy'],['Dia da semana','string','Dia da semana'],['UF','string','UF'],['Regional','string','Regional'],['BR','string','BR'],['Tipo de acidente','string','Tipo de acidente'],['Causa do acidente','string','Causa do acidente'],['Fase do dia','string','Fase do dia'],['Condição meteorológica','string','Condição meteorológica'],['Tipo de pista','string','Tipo de pista'],['Mês','int64','Mês','0'],['Mortos','int64','Mortos',null,true],['Feridos','int64','Feridos',null,true],['Total de vítimas','int64','Total de vítimas',null,true],['Acidente fatal','int64','Acidente fatal',null,true],['Fim de semana','int64','Fim de semana',null,true]
];
const measures=[
 ['Total de acidentes','COUNTROWS(Acidentes)','#,##0'],['Acidentes fatais','SUM(Acidentes[Acidente fatal])','#,##0'],['% de acidentes fatais','DIVIDE([Acidentes fatais], [Total de acidentes])','0.00%'],['Total de mortos','SUM(Acidentes[Mortos])','#,##0'],['Total de feridos','SUM(Acidentes[Feridos])','#,##0'],['Total de vítimas','SUM(Acidentes[Total de vítimas])','#,##0'],['Letalidade operacional','DIVIDE([Total de mortos], [Total de vítimas])','0.00%']
];
let tmdl='table Acidentes\n\n';
for(const [name,expr,fmt] of measures) tmdl+=`\tmeasure '${name}' = ${expr}\n\t\tformatString: ${fmt}\n\n`;
for(const [name,type,source,fmt,hidden] of columns){
 const q= /[\s'\.=:]/.test(name) ? `'${name.replace(/'/g,"''")}'` : name;
 tmdl+=`\tcolumn ${q}\n\t\tdataType: ${type}\n`;
 if(fmt) tmdl+=`\t\tformatString: ${fmt}\n`;
 if(hidden) tmdl+='\t\tisHidden\n';
 tmdl+=`\t\tsummarizeBy: none\n\t\tsourceColumn: ${source}\n\n`;
}
tmdl+=`\tpartition Acidentes = m\n\t\tmode: import\n\t\tsource =\n${m.split('\n').map(x=>'\t\t\t'+x).join('\n')}\n`;
fs.writeFileSync(path.join(model,'definition.pbism'),JSON.stringify({$schema:'https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json',version:'4.2',settings:{qnaEnabled:false}},null,2)+'\n');
fs.writeFileSync(path.join(model,'.platform'),JSON.stringify({$schema:'https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.1.0/schema.json',metadata:{type:'SemanticModel',displayName:'ativida_apont_Danilo'},config:{version:'2.0',logicalId:'56493014-6d78-4d35-8a16-4385ce6952d3'}},null,2)+'\n');
fs.writeFileSync(path.join(definition,'database.tmdl'),'database 7ab2f437-45b0-4b33-90b6-e781abd11f9a\n\tcompatibilityLevel: 1702\n\tcompatibilityMode: powerBI\n\tlanguage: 1046\n');
fs.writeFileSync(path.join(definition,'model.tmdl'),'model Model\n\tculture: pt-BR\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tdiscourageImplicitMeasures\n\tannotation __PBI_TimeIntelligenceEnabled = 0\n\tsourceQueryCulture: pt-BR\n\tref table Acidentes\n');
fs.writeFileSync(path.join(definition,'tables','Acidentes.tmdl'),tmdl);
console.log('TMDL model files generated.');

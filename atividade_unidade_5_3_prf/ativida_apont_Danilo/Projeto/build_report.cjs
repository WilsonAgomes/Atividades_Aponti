const fs = require('fs');
const path = require('path');
const root = process.argv[2];
const report = path.join(root, 'ativida_apont_Danilo.Report');
const defs = path.join(report, 'definition');
const pagesDir = path.join(defs, 'pages');
const ids = {
  overview: '8eb56f5eed664d3b930d',
  severity: 'ca783312c1ec41648b11',
  geography: 'ea99046940b248c29c12'
};
const measureField = name => ({field:{Measure:{Expression:{SourceRef:{Entity:'Acidentes'}},Property:name}},queryRef:`Acidentes.${name}`,nativeQueryRef:name});
const columnField = name => ({field:{Column:{Expression:{SourceRef:{Entity:'Acidentes'}},Property:name}},queryRef:`Acidentes.${name}`,nativeQueryRef:name});
const visual = (name,type,position,roles,sort) => {
  const queryState = {};
  for (const [role, projections] of Object.entries(roles)) queryState[role] = {projections};
  const v = {$schema:'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json',name,position,visual:{visualType:type,query:{queryState}}};
  if (sort) v.visual.query.sortDefinition = sort;
  return v;
};
function saveVisual(pageId, fileName, spec) {
  const dir = path.join(pagesDir,pageId,'visuals',fileName);
  fs.mkdirSync(dir,{recursive:true});
  fs.writeFileSync(path.join(dir,'visual.json'),JSON.stringify(spec,null,2)+'\n','utf8');
}
function savePage(id, displayName) {
  const dir=path.join(pagesDir,id);
  fs.mkdirSync(path.join(dir,'visuals'),{recursive:true});
  fs.writeFileSync(path.join(dir,'page.json'),JSON.stringify({$schema:'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json',name:id,displayName,displayOption:'FitToPage',height:720,width:1280},null,2)+'\n','utf8');
}
function chartSort(measure) { return {sort:[{field:{Measure:{Expression:{SourceRef:{Entity:'Acidentes'}},Property:measure}},direction:'Descending'}],isDefaultSort:false}; }
// Keep the scaffolded page, rename it and create two additional pages.
const first=path.join(pagesDir,ids.overview,'page.json');
const p1=JSON.parse(fs.readFileSync(first,'utf8')); p1.displayName='Panorama';
fs.writeFileSync(first,JSON.stringify(p1,null,2)+'\n','utf8');
savePage(ids.severity,'Gravidade e contexto');
savePage(ids.geography,'Distribuição regional');
fs.writeFileSync(path.join(pagesDir,'pages.json'),JSON.stringify({$schema:'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json',pageOrder:[ids.overview,ids.severity,ids.geography],activePageName:ids.overview},null,2)+'\n','utf8');
// Panorama: five headline measures, monthly trend and leading accident types.
saveVisual(ids.overview,'a0010000000000000001',visual('a0010000000000000001','cardVisual',{x:24,y:18,z:1000,width:1232,height:150,tabOrder:1000},{Data:['Total de acidentes','Acidentes fatais','% de acidentes fatais','Total de mortos','Total de feridos'].map(measureField)}));
saveVisual(ids.overview,'a0010000000000000002',visual('a0010000000000000002','lineChart',{x:24,y:184,z:2000,width:770,height:500,tabOrder:2000},{Category:[columnField('Data')],Y:[measureField('Total de acidentes'),measureField('Acidentes fatais')]}));
saveVisual(ids.overview,'a0010000000000000003',visual('a0010000000000000003','clusteredBarChart',{x:810,y:184,z:3000,width:446,height:500,tabOrder:3000},{Category:[columnField('Tipo de acidente')],Y:[measureField('Total de acidentes')],Tooltips:[measureField('% de acidentes fatais')]},chartSort('Total de acidentes')));
// Gravidade/contexto: proportions by road design and lighting; weather breakdown.
saveVisual(ids.severity,'b0010000000000000001',visual('b0010000000000000001','clusteredBarChart',{x:24,y:24,z:1000,width:600,height:310,tabOrder:1000},{Category:[columnField('Tipo de pista')],Y:[measureField('% de acidentes fatais')],Tooltips:[measureField('Total de acidentes'),measureField('Acidentes fatais')]},chartSort('% de acidentes fatais')));
saveVisual(ids.severity,'b0010000000000000002',visual('b0010000000000000002','clusteredBarChart',{x:650,y:24,z:2000,width:606,height:310,tabOrder:2000},{Category:[columnField('Fase do dia')],Y:[measureField('% de acidentes fatais')],Tooltips:[measureField('Total de acidentes'),measureField('Acidentes fatais')]},chartSort('% de acidentes fatais')));
saveVisual(ids.severity,'b0010000000000000003',visual('b0010000000000000003','clusteredBarChart',{x:24,y:356,z:3000,width:1232,height:332,tabOrder:3000},{Category:[columnField('Condição meteorológica')],Y:[measureField('Total de acidentes')],Tooltips:[measureField('% de acidentes fatais')]},chartSort('Total de acidentes')));
// Geography: compare absolute volume and proportional fatality by state.
saveVisual(ids.geography,'c0010000000000000001',visual('c0010000000000000001','clusteredBarChart',{x:24,y:24,z:1000,width:600,height:640,tabOrder:1000},{Category:[columnField('UF')],Y:[measureField('Total de acidentes')],Tooltips:[measureField('Acidentes fatais'),measureField('% de acidentes fatais')]},chartSort('Total de acidentes')));
saveVisual(ids.geography,'c0010000000000000002',visual('c0010000000000000002','clusteredBarChart',{x:650,y:24,z:2000,width:606,height:640,tabOrder:2000},{Category:[columnField('UF')],Y:[measureField('% de acidentes fatais')],Tooltips:[measureField('Total de acidentes'),measureField('Acidentes fatais')]},chartSort('% de acidentes fatais')));
// Update report title/metadata while preserving the scaffold's report defaults.
console.log('PBIR pages and visuals generated.');

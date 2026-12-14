param([Parameter(Mandatory=$true)][int]$Porta)
$ErrorActionPreference='Stop'
$bin='C:\Program Files\Microsoft Power BI Desktop\bin'
$null=[Reflection.Assembly]::LoadFrom("$bin\Microsoft.AnalysisServices.Server.Tabular.dll")
$srv=New-Object Microsoft.AnalysisServices.Tabular.Server
$srv.Connect("localhost:$Porta")
$db=$srv.Databases[0]
if(-not $db.Model.Tables.Contains('DimVia') -or -not $db.Model.Tables.Contains('FatoAcidentes')) {throw 'Modelo diferente do esperado'}
if(-not $db.Model.Expressions['CaminhoCSV'].Expression.Contains('atividade_unidade_6_prf')) {throw 'Fonte diferente da atividade'}
$expr=$db.Model.Expressions['BaseAnalitica']
$expr.Expression=$expr.Expression.Replace('Table.ReplaceValue(Cabecalhos, "", "NÃO INFORMADO", Replacer.ReplaceValue, {"regional", "delegacia", "uop"})', 'Table.TransformColumns(Cabecalhos, List.Transform({"regional", "delegacia", "uop"}, (c) => {c, each if _ = null or Text.Trim(_) = "" then "NÃO INFORMADO" else _, type text}))')
$db.Model.Tables['FatoAcidentes'].Description='Uma linha por acidente identificado por id na base analítica tratada PRF 2025. Contagens de vítimas e veículos são aditivas. Horário e indicadores por ocorrência são preservados.'
$db.Model.Tables['DimLocalidade'].Description='Localização geográfica detalhada e unidade administrativa da ocorrência. Coordenadas e km preservados; ausência administrativa identificada como NÃO INFORMADO.'
$db.Model.Tables['DimData'].Description='Calendário completo de 2025, com meses e dias da semana ordenados cronologicamente.'
$null=$db.Model.SaveChanges()
foreach($name in @('DimData','DimCausa','DimTipoAcidente','DimVia','DimContexto','DimLocalidade','FatoAcidentes')) {
    Write-Output "Carregando $name"
    $db.Model.Tables[$name].RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Full)
    $null=$db.Model.SaveChanges()
    Write-Output "Concluido $name"
}
$rels=@($db.Model.Relationships | ForEach-Object { [ordered]@{fato=$_.FromTable.Name;chave_fato=$_.FromColumn.Name;dimensao=$_.ToTable.Name;chave_dimensao=$_.ToColumn.Name;ativo=$_.IsActive;cardinalidade_fato=$_.FromCardinality.ToString();cardinalidade_dimensao=$_.ToCardinality.ToString();filtro=$_.CrossFilteringBehavior.ToString()} })
$srv.Disconnect()
$null=[Reflection.Assembly]::LoadFrom("$bin\Microsoft.PowerBI.AdomdClient.dll")
$conn=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=localhost:$Porta")
$conn.Open()
function Query($text) {
    $cmd=$conn.CreateCommand();$cmd.CommandText=$text;$r=$cmd.ExecuteReader();$rows=@()
    while($r.Read()) {
        $o=[ordered]@{}; for($i=0;$i -lt $r.FieldCount;$i++) {$o[$r.GetName($i)]=$r.GetValue($i)}
        $rows+=,$o
    }
    $r.Close(); return $rows
}
$totais=Query 'EVALUATE ROW("acidentes", [Total Acidentes], "ids_distintos", DISTINCTCOUNT(FatoAcidentes[id]), "mortos", [Total Mortos], "feridos", [Total Feridos], "feridos_leves", SUM(FatoAcidentes[feridos_leves]), "feridos_graves", SUM(FatoAcidentes[feridos_graves]), "total_vitimas", [Total Vitimas], "acidentes_fatais", [Acidentes Fatais], "pessoas", SUM(FatoAcidentes[pessoas]), "veiculos", SUM(FatoAcidentes[veiculos]), "ilesos", SUM(FatoAcidentes[ilesos]), "ignorados", SUM(FatoAcidentes[ignorados]))'
$dimensoes=Query 'EVALUATE ROW("DimData",COUNTROWS(DimData),"DimCausa",COUNTROWS(DimCausa),"DimTipoAcidente",COUNTROWS(DimTipoAcidente),"DimVia",COUNTROWS(DimVia),"DimContexto",COUNTROWS(DimContexto),"DimLocalidade",COUNTROWS(DimLocalidade))'
$orf=Query 'EVALUATE ROW("sem_data",COALESCE(COUNTROWS(FILTER(FatoAcidentes,ISBLANK(RELATED(DimData[data])))),0),"sem_causa",COALESCE(COUNTROWS(FILTER(FatoAcidentes,ISBLANK(RELATED(DimCausa[id_causa])))),0),"sem_tipo",COALESCE(COUNTROWS(FILTER(FatoAcidentes,ISBLANK(RELATED(DimTipoAcidente[id_tipo_acidente])))),0),"sem_via",COALESCE(COUNTROWS(FILTER(FatoAcidentes,ISBLANK(RELATED(DimVia[id_via])))),0),"sem_contexto",COALESCE(COUNTROWS(FILTER(FatoAcidentes,ISBLANK(RELATED(DimContexto[id_contexto])))),0),"sem_localidade",COALESCE(COUNTROWS(FILTER(FatoAcidentes,ISBLANK(RELATED(DimLocalidade[id_localidade])))),0))'
$mensal=Query 'EVALUATE SUMMARIZECOLUMNS(DimData[mes_num],"Acidentes",[Total Acidentes],"Mortos",[Total Mortos],"Vitimas",[Total Vitimas]) ORDER BY DimData[mes_num]'
$conn.Close()
$result=[ordered]@{totais=$totais;dimensoes=$dimensoes;chaves_sem_correspondencia=$orf;relacionamentos=$rels;mensal=$mensal}
$result | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath "$PSScriptRoot\validacao\validacao_powerbi.json" -Encoding utf8
$result | ConvertTo-Json -Depth 8

param(
    [string]$DeliveryFolder = 'entrega\ENVIAR_NO_MOODLE_Atividade_5'
)
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$deliver = Join-Path $root $DeliveryFolder
$project = Join-Path $deliver 'Atividade_5_Unidade_6_PRF_2025'
$report = Join-Path $project 'Atividade4.Report'
$model = Join-Path $project 'Atividade4.SemanticModel'
$pagesDir = Join-Path $report 'definition\pages'
if (-not (Test-Path -LiteralPath $project)) { throw "Projeto copiado não encontrado: $project" }
$oldPbip = Join-Path $project 'Atividade_4_Unidade_6_PRF_2025.pbip'
$newPbip = Join-Path $project 'Atividade_5_Unidade_6_PRF_2025.pbip'
Rename-Item -LiteralPath $oldPbip -NewName (Split-Path $newPbip -Leaf)
$csv = Join-Path $project 'dados\base_analitica_prf_2025.csv'
$exprPath = Join-Path $model 'definition\expressions.tmdl'
$expr = Get-Content -LiteralPath $exprPath -Raw
$expr = [regex]::Replace($expr, '(?m)(expression CaminhoCSV = ")[^"]*(")', ('$1' + $csv.Replace('\','\\') + '$2'))
Set-Content -LiteralPath $exprPath -Value $expr -Encoding utf8
$fatoPath = Join-Path $model 'definition\tables\FatoAcidentes.tmdl'
$fato = Get-Content -LiteralPath $fatoPath -Raw
if ($fato -notmatch "measure 'Acidentes Graves'") {
    $fato += "`n`n`tmeasure 'Acidentes Graves' = SUM(FatoAcidentes[acidente_grave])`n`t`tformatString: #,##0`n`t`tlineageTag: b5a00005-0000-4000-8000-000000000001`n`n`tmeasure 'Percentual de Acidentes Graves' = DIVIDE([Acidentes Graves], [Total Acidentes])`n`t`tformatString: 0.00%`n`t`tlineageTag: b5a00005-0000-4000-8000-000000000002`n"
    Set-Content -LiteralPath $fatoPath -Value $fato -Encoding utf8
}
$script:serial = 0
function New-ColumnProjection([string]$Entity, [string]$Property) {
    [ordered]@{ field = [ordered]@{ Column = [ordered]@{ Expression = [ordered]@{ SourceRef = [ordered]@{ Entity = $Entity } }; Property = $Property } }; queryRef = "$Entity.$Property"; nativeQueryRef = $Property; active = $true }
}
function New-MeasureProjection([string]$Property) {
    [ordered]@{ field = [ordered]@{ Measure = [ordered]@{ Expression = [ordered]@{ SourceRef = [ordered]@{ Entity = 'FatoAcidentes' } }; Property = $Property } }; queryRef = "FatoAcidentes.$Property"; nativeQueryRef = $Property }
}
function New-VisualId { $script:serial++; 'v5' + $script:serial.ToString('D18') }
function Save-Visual([string]$Page, [hashtable]$Visual) {
    $id = New-VisualId; $Visual.name = $id; $Visual.position.z = $script:serial * 1000; $Visual.position.tabOrder = $script:serial * 1000
    $folder = Join-Path (Join-Path $pagesDir $Page) 'visuals'; $visualDir = Join-Path $folder $id
    New-Item -ItemType Directory -Path $visualDir -Force | Out-Null
    $Visual | ConvertTo-Json -Depth 32 | Set-Content -LiteralPath (Join-Path $visualDir 'visual.json') -Encoding utf8
}
function New-TitleObject([string]$Title) {
    [ordered]@{ title = @([ordered]@{ properties = [ordered]@{ show = [ordered]@{ expr = [ordered]@{ Literal = [ordered]@{ Value = 'true' } } }; text = [ordered]@{ expr = [ordered]@{ Literal = [ordered]@{ Value = "'$Title'" } } } } }) }
}
function Add-Card([string]$Page, [string]$Measure, [string]$Title, [int]$X, [int]$Y, [int]$W, [int]$H) {
    $visual = [ordered]@{ visualType = 'cardVisual'; query = [ordered]@{ queryState = [ordered]@{ Data = [ordered]@{ projections = @((New-MeasureProjection $Measure)) } } }; objects = New-TitleObject $Title }
    Save-Visual $Page ([ordered]@{ '$schema' = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json'; name = ''; position = [ordered]@{ x = $X; y = $Y; z = 0; width = $W; height = $H; tabOrder = 0 }; visual = $visual })
}
function Add-Chart([string]$Page, [string]$Type, [string]$Entity, [string]$Category, [string]$Measure, [string]$Title, [int]$X, [int]$Y, [int]$W, [int]$H, [string]$LegendEntity = '', [string]$Legend = '', [string]$SortMeasure = '') {
    $state = [ordered]@{ Category = [ordered]@{ projections = @((New-ColumnProjection $Entity $Category)) }; Y = [ordered]@{ projections = @((New-MeasureProjection $Measure)) } }
    if ($LegendEntity -and $Legend) { $state.Series = [ordered]@{ projections = @((New-ColumnProjection $LegendEntity $Legend)) } }
    $query = [ordered]@{ queryState = $state }
    if ($SortMeasure) { $sort = New-MeasureProjection $SortMeasure; $query.sortDefinition = [ordered]@{ sort = @([ordered]@{ field = $sort.field; direction = 'Descending' }); isDefaultSort = $false } }
    $chartTitle = New-TitleObject $Title
    $visual = [ordered]@{ visualType = $Type; query = $query; drillFilterOtherVisuals = $true; visualContainerObjects = [ordered]@{ title = $chartTitle.title; subTitle = @([ordered]@{ properties = [ordered]@{ show = [ordered]@{ expr = [ordered]@{ Literal = [ordered]@{ Value = 'false' } } } } }) } }
    Save-Visual $Page ([ordered]@{ '$schema' = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json'; name = ''; position = [ordered]@{ x = $X; y = $Y; z = 0; width = $W; height = $H; tabOrder = 0 }; visual = $visual })
}
function Add-Slicers([string]$Page) {
    $defs = @(@{ entity='DimLocalidade'; property='uf'; x=24 }, @{ entity='DimTipoAcidente'; property='tipo_acidente'; x=328 }, @{ entity='DimData'; property='mes'; x=632 })
    foreach ($def in $defs) {
        $projection = New-ColumnProjection $def.entity $def.property
        $visual = [ordered]@{ visualType='slicer'; query=[ordered]@{ queryState=[ordered]@{ Values=[ordered]@{ projections=@($projection) } } }; drillFilterOtherVisuals=$true; objects=[ordered]@{ data=@([ordered]@{ properties=[ordered]@{ mode=[ordered]@{ expr=[ordered]@{ Literal=[ordered]@{ Value="'Dropdown'" } } } } }) } }
        Save-Visual $Page ([ordered]@{ '$schema'='https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json'; name=''; position=[ordered]@{ x=$def.x; y=16; z=0; width=280; height=88; tabOrder=0 }; visual=$visual })
    }
}
$newPages = @(@{ id='CausasTipos'; label='Causas e Tipos' }, @{ id='FatoresGravidade'; label='Fatores da Gravidade' }, @{ id='CruzamentosFatais'; label='Cruzamentos com Acidente Fatal' }, @{ id='SegmentosCriticos'; label='Segmentos Críticos' })
foreach ($page in $newPages) {
    $pageDir = Join-Path $pagesDir $page.id
    if (Test-Path -LiteralPath $pageDir) { throw "Página já existe: $($page.id)" }
    New-Item -ItemType Directory -Path (Join-Path $pageDir 'visuals') -Force | Out-Null
    $pageJson = [ordered]@{ '$schema'='https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json'; name=$page.id; displayName=$page.label; displayOption='FitToPage'; height=720; width=1280 }
    $pageJson | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $pageDir 'page.json') -Encoding utf8
}
$pagesMetaPath = Join-Path $pagesDir 'pages.json'
$pagesMeta = Get-Content -LiteralPath $pagesMetaPath -Raw | ConvertFrom-Json
$pagesMeta.pageOrder = @($pagesMeta.pageOrder) + @($newPages | ForEach-Object { $_.id })
$pagesMeta | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $pagesMetaPath -Encoding utf8
Add-Slicers 'CausasTipos'
Add-Card 'CausasTipos' 'Acidentes Fatais' 'Acidentes fatais' 24 120 580 120
Add-Card 'CausasTipos' 'Percentual de Acidentes Fatais' 'Percentual fatal' 636 120 620 120
Add-Chart 'CausasTipos' 'clusteredBarChart' 'DimCausa' 'causa_acidente' 'Acidentes Fatais' 'Acidentes fatais por causa' 24 270 600 410 '' '' 'Acidentes Fatais'
Add-Chart 'CausasTipos' 'clusteredBarChart' 'DimTipoAcidente' 'tipo_acidente' 'Percentual de Acidentes Fatais' 'Percentual fatal por tipo de acidente' 650 270 606 410 '' '' 'Percentual de Acidentes Fatais'
Add-Slicers 'FatoresGravidade'
Add-Chart 'FatoresGravidade' 'clusteredBarChart' 'DimContexto' 'fase_dia' 'Percentual de Acidentes Fatais' 'Percentual fatal por fase do dia' 24 120 600 540 '' '' 'Percentual de Acidentes Fatais'
Add-Chart 'FatoresGravidade' 'clusteredBarChart' 'DimVia' 'tipo_pista' 'Percentual de Acidentes Graves' 'Acidentes graves por tipo de pista' 650 120 606 540 '' '' 'Percentual de Acidentes Graves'
Add-Slicers 'CruzamentosFatais'
Add-Chart 'CruzamentosFatais' 'clusteredBarChart' 'DimCausa' 'causa_acidente' 'Acidentes Fatais' 'Acidentes fatais por causa e fase do dia' 24 120 600 540 'DimContexto' 'fase_dia' 'Acidentes Fatais'
Add-Chart 'CruzamentosFatais' 'clusteredBarChart' 'DimTipoAcidente' 'tipo_acidente' 'Percentual de Acidentes Fatais' 'Percentual fatal por tipo e fase do dia' 650 120 606 540 'DimContexto' 'fase_dia' 'Percentual de Acidentes Fatais'
Add-Slicers 'SegmentosCriticos'
Add-Card 'SegmentosCriticos' 'Acidentes Fatais' 'Acidentes fatais no recorte' 24 120 580 120
Add-Card 'SegmentosCriticos' 'Percentual de Acidentes Fatais' 'Percentual fatal no recorte' 636 120 620 120
Add-Chart 'SegmentosCriticos' 'clusteredBarChart' 'DimLocalidade' 'municipio' 'Acidentes Fatais' 'Municípios com mais acidentes fatais' 24 270 600 410 '' '' 'Acidentes Fatais'
Add-Chart 'SegmentosCriticos' 'clusteredBarChart' 'DimLocalidade' 'br_formatada' 'Acidentes Fatais' 'Rodovias federais com mais acidentes fatais' 650 270 606 410 '' '' 'Acidentes Fatais'
$hyp = @(
'ATIVIDADE 5 — HIPÓTESES PARA INVESTIGAR NO MÓDULO 7',
'Base: registros de acidentes da PRF em 2025.',
'',
'1. Acidentes registrados na madrugada apresentam percentual de fatalidade maior que os registrados em outras fases do dia.',
'2. Em rodovias de pista simples, acidentes em trechos curvos apresentam maior percentual de acidentes graves que em trechos retos.',
'3. O percentual de acidentes fatais varia conforme a condição meteorológica, mesmo após comparar tipos de acidente semelhantes.',
'4. A combinação entre tipo de acidente e fase do dia está associada a diferentes volumes e proporções de acidentes fatais.',
'5. Alguns municípios e rodovias concentram maior número de acidentes fatais; verificar se a concentração persiste após considerar o volume de acidentes do local.',
'',
'Como testar: comparar contagens e percentuais, aplicar filtros equivalentes, observar o tamanho das amostras e validar resultados com tabelas cruzadas. Trate os itens como hipóteses, não como conclusões causais.',
'',
'Limitação importante: a base contém acidentes registrados, mas não mede o fluxo de veículos ou a distância percorrida em cada trecho. Portanto, contagens e percentuais descrevem os registros e não estimam, sozinhos, o risco por veículo ou por quilômetro. Municípios ou trechos com poucos registros podem apresentar percentuais instáveis.'
) -join [Environment]::NewLine
Set-Content -LiteralPath (Join-Path $project 'HIPOTESES_MODULO_7.txt') -Value $hyp -Encoding utf8
$readme = @(
'ATIVIDADE 5 — PÁGINAS ANALÍTICAS ORIENTADAS AO ALVO',
'',
'Abra o arquivo Atividade_5_Unidade_6_PRF_2025.pbip no Power BI Desktop. O projeto preserva as quatro páginas da Atividade 4 e acrescenta quatro páginas: Causas e Tipos, Fatores da Gravidade, Cruzamentos com Acidente Fatal e Segmentos Críticos. As páginas incluem segmentadores de UF, tipo de acidente e mês.',
'',
'O arquivo HIPOTESES_MODULO_7.txt registra cinco hipóteses para investigação e explica a limitação de não haver medida de exposição ao tráfego.',
'',
'A pasta dados contém a base utilizada. Se abrir o projeto em outro computador, ajuste o parâmetro CaminhoCSV no Power Query para apontar ao CSV incluído nesta pasta. O ZIP contém o projeto PBIP; não é um arquivo PBIX.'
) -join [Environment]::NewLine
Set-Content -LiteralPath (Join-Path $project 'LEIA-ME-Atividade-5.txt') -Value $readme -Encoding utf8
Write-Output "Páginas: $((Get-Content -LiteralPath $pagesMetaPath -Raw | ConvertFrom-Json).pageOrder -join ', ')"
Write-Output "Visuais nas páginas novas: $((Get-ChildItem $pagesDir -Directory | Where-Object { $_.Name -in @('CausasTipos','FatoresGravidade','CruzamentosFatais','SegmentosCriticos') } | Get-ChildItem -Recurse -Filter visual.json | Measure-Object).Count)"


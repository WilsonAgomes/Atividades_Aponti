param()
$ErrorActionPreference = 'Stop'

$root = $PSScriptRoot
$sourceProject = Join-Path $root 'projeto'
$project = Join-Path $root 'projeto_atividade_4'
if (Test-Path -LiteralPath $project) { throw "Projeto já existe: $project" }
Copy-Item -LiteralPath $sourceProject -Destination $project -Recurse

$oldPbip = Join-Path $project 'Atividade_2_Unidade_6_PRF_2025.pbip'
Rename-Item -LiteralPath $oldPbip -NewName 'Atividade_4_Unidade_6_PRF_2025.pbip'
Rename-Item -LiteralPath (Join-Path $project 'PRF2025.Report') -NewName 'Atividade4.Report'
Rename-Item -LiteralPath (Join-Path $project 'PRF2025.SemanticModel') -NewName 'Atividade4.SemanticModel'

$pbipPath = Join-Path $project 'Atividade_4_Unidade_6_PRF_2025.pbip'
$pbip = Get-Content -LiteralPath $pbipPath -Raw | ConvertFrom-Json
$pbip.artifacts[0].report.path = 'Atividade4.Report'
$pbip | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $pbipPath -Encoding utf8

$pbirPath = Join-Path $project 'Atividade4.Report\definition.pbir'
$pbir = Get-Content -LiteralPath $pbirPath -Raw | ConvertFrom-Json
$pbir.datasetReference.byPath.path = '../Atividade4.SemanticModel'
$pbir | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $pbirPath -Encoding utf8

$factsPath = Join-Path $project 'Atividade4.SemanticModel\definition\tables\FatoAcidentes.tmdl'
$facts = Get-Content -LiteralPath $factsPath -Raw
$facts = $facts.Replace("measure 'Taxa Acidentes Fatais'", "measure 'Percentual de Acidentes Fatais'")
$facts = $facts.Replace("measure 'Letalidade Vitimas'", "measure 'Taxa de Letalidade'")
Set-Content -LiteralPath $factsPath -Value $facts -Encoding utf8

$pagesDir = Join-Path $project 'Atividade4.Report\definition\pages'
$overviewDir = Join-Path $pagesDir 'Modelo'
Rename-Item -LiteralPath $overviewDir -NewName 'VisaoGeral'
$script:serial = 0

function New-ColumnProjection([string]$Entity, [string]$Property) {
    [ordered]@{
        field = [ordered]@{ Column = [ordered]@{
            Expression = [ordered]@{ SourceRef = [ordered]@{ Entity = $Entity } }
            Property = $Property
        } }
        queryRef = "$Entity.$Property"
        nativeQueryRef = $Property
    }
}

function New-MeasureProjection([string]$Property) {
    [ordered]@{
        field = [ordered]@{ Measure = [ordered]@{
            Expression = [ordered]@{ SourceRef = [ordered]@{ Entity = 'FatoAcidentes' } }
            Property = $Property
        } }
        queryRef = "FatoAcidentes.$Property"
        nativeQueryRef = $Property
    }
}

function New-VisualId {
    $script:serial++
    'v4' + $script:serial.ToString('D18')
}

function Save-Visual([string]$Page, [hashtable]$Visual) {
    $id = New-VisualId
    $Visual.name = $id
    $Visual.position.z = $script:serial * 1000
    $Visual.position.tabOrder = $script:serial * 1000
    $folder = Join-Path (Join-Path $pagesDir $Page) 'visuals'
    $visualDir = Join-Path $folder $id
    New-Item -ItemType Directory -Path $visualDir -Force | Out-Null
    $Visual | ConvertTo-Json -Depth 32 | Set-Content -LiteralPath (Join-Path $visualDir 'visual.json') -Encoding utf8
}

function New-TitleObject([string]$Title) {
    [ordered]@{
        title = @([ordered]@{ properties = [ordered]@{
            show = [ordered]@{ expr = [ordered]@{ Literal = [ordered]@{ Value = 'true' } } }
            text = [ordered]@{ expr = [ordered]@{ Literal = [ordered]@{ Value = "'$Title'" } } }
        } })
    }
}

function Add-Card([string]$Page, [string]$Measure, [int]$X, [int]$Y, [int]$W, [int]$H) {
    $projection = New-MeasureProjection $Measure
    $visual = [ordered]@{
        visualType = 'cardVisual'
        query = [ordered]@{ queryState = [ordered]@{ Data = [ordered]@{ projections = @($projection) } } }
    }
    Save-Visual $Page ([ordered]@{
        '$schema' = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json'
        name = ''
        position = [ordered]@{ x = $X; y = $Y; z = 0; width = $W; height = $H; tabOrder = 0 }
        visual = $visual
    })
}

function Add-Chart([string]$Page, [string]$Type, [string]$CategoryEntity, [string]$Category, [string]$Measure, [string]$Title, [int]$X, [int]$Y, [int]$W, [int]$H, [string[]]$Tooltips = @(), [string]$SortMeasure = '') {
    $queryState = [ordered]@{
        Category = [ordered]@{ projections = @((New-ColumnProjection $CategoryEntity $Category)) }
        Y = [ordered]@{ projections = @((New-MeasureProjection $Measure)) }
    }
    if ($Tooltips.Count -gt 0) {
        $queryState.Tooltips = [ordered]@{ projections = @($Tooltips | ForEach-Object { New-MeasureProjection $_ }) }
    }
    $query = [ordered]@{ queryState = $queryState }
    if ($SortMeasure) {
        $sort = New-MeasureProjection $SortMeasure
        $query.sortDefinition = [ordered]@{
            sort = @([ordered]@{ field = $sort.field; direction = 'Descending' })
            isDefaultSort = $false
        }
    }
    $visual = [ordered]@{
        visualType = $Type
        query = $query
        drillFilterOtherVisuals = $true
        objects = New-TitleObject $Title
    }
    Save-Visual $Page ([ordered]@{
        '$schema' = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json'
        name = ''
        position = [ordered]@{ x = $X; y = $Y; z = 0; width = $W; height = $H; tabOrder = 0 }
        visual = $visual
    })
}

function Add-Slicers([string]$Page) {
    $defs = @(
        @{ entity = 'DimLocalidade'; property = 'uf'; x = 24 },
        @{ entity = 'DimTipoAcidente'; property = 'tipo_acidente'; x = 328 },
        @{ entity = 'DimData'; property = 'mes'; x = 632 }
    )
    foreach ($def in $defs) {
        $projection = New-ColumnProjection $def.entity $def.property
        $visual = [ordered]@{
            visualType = 'slicer'
            query = [ordered]@{ queryState = [ordered]@{ Values = [ordered]@{ projections = @($projection) } } }
            drillFilterOtherVisuals = $true
            objects = [ordered]@{ data = @([ordered]@{ properties = [ordered]@{
                mode = [ordered]@{ expr = [ordered]@{ Literal = [ordered]@{ Value = "'Dropdown'" } } }
            } }) }
        }
        Save-Visual $Page ([ordered]@{
            '$schema' = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.9.0/schema.json'
            name = ''
            position = [ordered]@{ x = $def.x; y = 16; z = 0; width = 280; height = 88; tabOrder = 0 }
            visual = $visual
        })
    }
}

$pageDefs = @(
    @{ id = 'VisaoGeral'; label = 'Visão Geral' },
    @{ id = 'Fatais'; label = 'Acidentes Fatais' },
    @{ id = 'Geografica'; label = 'Geográfica' },
    @{ id = 'Temporal'; label = 'Temporal' }
)
foreach ($page in $pageDefs) {
    $pageDir = Join-Path $pagesDir $page.id
    if (-not (Test-Path -LiteralPath $pageDir)) { New-Item -ItemType Directory -Path $pageDir -Force | Out-Null }
    $pageJson = [ordered]@{
        '$schema' = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json'
        name = $page.id
        displayName = $page.label
        displayOption = 'FitToPage'
        height = 720
        width = 1280
    }
    $pageJson | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $pageDir 'page.json') -Encoding utf8
    New-Item -ItemType Directory -Path (Join-Path $pageDir 'visuals') -Force | Out-Null
}

$pagesMeta = [ordered]@{
    '$schema' = 'https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json'
    pageOrder = @('VisaoGeral', 'Fatais', 'Geografica', 'Temporal')
    activePageName = 'VisaoGeral'
}
$pagesMeta | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $pagesDir 'pages.json') -Encoding utf8

$m = @{
    accidents = 'Total Acidentes'
    deaths = 'Total Mortos'
    injuries = 'Total Feridos'
    fatalities = 'Acidentes Fatais'
    fatalRate = 'Percentual de Acidentes Fatais'
    lethality = 'Taxa de Letalidade'
}

Add-Slicers 'VisaoGeral'
Add-Card 'VisaoGeral' $m.accidents 24 120 290 145
Add-Card 'VisaoGeral' $m.deaths 330 120 290 145
Add-Card 'VisaoGeral' $m.injuries 636 120 290 145
Add-Card 'VisaoGeral' $m.fatalities 942 120 314 145
Add-Chart 'VisaoGeral' 'lineChart' 'DimData' 'mes' $m.accidents 'Acidentes registrados por mês' 24 286 1232 400 @($m.fatalities, $m.fatalRate) $m.accidents

Add-Slicers 'Fatais'
Add-Card 'Fatais' $m.fatalities 24 120 384 130
Add-Card 'Fatais' $m.fatalRate 448 120 384 130
Add-Card 'Fatais' $m.lethality 872 120 384 130
Add-Chart 'Fatais' 'clusteredBarChart' 'DimTipoAcidente' 'tipo_acidente' $m.fatalities 'Acidentes fatais por tipo' 24 270 600 410 @($m.accidents, $m.fatalRate) $m.fatalities
Add-Chart 'Fatais' 'clusteredBarChart' 'DimContexto' 'fase_dia' $m.fatalRate 'Percentual fatal por fase do dia' 650 270 606 410 @($m.accidents, $m.fatalities) $m.fatalRate

Add-Slicers 'Geografica'
Add-Chart 'Geografica' 'clusteredBarChart' 'DimLocalidade' 'uf' $m.accidents 'Volume de acidentes por UF' 24 120 606 560 @($m.fatalities, $m.fatalRate) $m.accidents
Add-Chart 'Geografica' 'clusteredBarChart' 'DimLocalidade' 'uf' $m.fatalRate 'Percentual fatal por UF' 650 120 606 560 @($m.accidents, $m.fatalities) $m.fatalRate

Add-Slicers 'Temporal'
Add-Chart 'Temporal' 'lineChart' 'DimData' 'mes' $m.accidents 'Evolução mensal de acidentes' 24 120 1232 270 @($m.fatalities, $m.fatalRate) $m.accidents
Add-Chart 'Temporal' 'clusteredColumnChart' 'DimData' 'dia_semana' $m.accidents 'Acidentes por dia da semana' 24 412 600 278 @($m.fatalities) $m.accidents
Add-Chart 'Temporal' 'clusteredBarChart' 'DimContexto' 'fase_dia' $m.accidents 'Acidentes por fase do dia' 650 412 606 278 @($m.fatalRate) $m.accidents

Write-Output "Projeto criado em: $project"
Write-Output "Visuais criados: $((Get-ChildItem $pagesDir -Filter visual.json -Recurse | Measure-Object).Count)"

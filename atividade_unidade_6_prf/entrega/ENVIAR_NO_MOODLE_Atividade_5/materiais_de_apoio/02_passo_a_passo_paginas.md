# Roteiro das 4 paginas adicionais

Produto esperado: quatro paginas que distinguem volume, proporcao,
associacao e hipotese explicativa. Tempo previsto: 80 minutos.

## Pagina 1 - Causas e Tipos (passo 1)  | foco: VOLUME + PROPORCAO
- Cartoes: [Total Acidentes], [Acidentes Fatais], [% Fatais].
- Barras horizontais: dcausa[causa_acidente] x [Total Acidentes]
  (Top 10, ordem decrescente).
- Barras horizontais: causa x [% Fatais] (use filtro [Amostra Minima] = 1).
- Matriz: tipo_acidente com [Total Acidentes], [Acidentes Fatais], [% Fatais].
- Titulo sugerido: "Quais causas e tipos mais acontecem e quais mais matam".

## Pagina 2 - Fatores Associados a Gravidade (passo 2)  | foco: ASSOCIACAO
- Quatro a cinco graficos de colunas com [% Fatais] por:
  condicao meteorologica, fase do dia, tipo de pista, tracado da via,
  dia da semana (dcalendario).
- Linha de constante/referencia com [% Fatais Geral] em cada grafico.
- Segmentacao por UF (opcional).
- Titulo sugerido: "Fatores que elevam a proporcao de acidentes fatais".

## Pagina 3 - Cruzamentos entre Variaveis (passo 3)  | foco: ASSOCIACAO
- Matriz A: fase_dia (linhas) x condicao meteorologica (colunas), valor
  [% Fatais], formatacao condicional (escala de cor).
- Matriz B: tipo_acidente x tipo_pista, valor [% Fatais].
- Em cada matriz inclua [Total Acidentes] (tooltip ou segunda matriz) para
  nao se enganar com celulas de poucos casos.
- Minimo exigido: 2 cruzamentos. Faca 3 se der tempo (dia da semana x fase do dia).

## Pagina 4 - Cruzamentos com acidente_fatal + Segmentos Criticos (passos 4 e 5)
Se preferir, separe em duas paginas (assim voce entrega mais de 4 paginas
analiticas, o que nao prejudica).

### 4A - Cruzamentos com acidente_fatal (passo 4)
- Segmentacao (slicer) por acidente_fatal (0/1).
- Compare a distribuicao de causa, fase do dia e tipo de pista entre fatais
  e nao fatais (barras 100% empilhadas por acidente_fatal).

### 4B - Segmentos criticos (passo 5)
- Tabela: UF, BR, km (ou municipio) com [Total Acidentes], [Acidentes Fatais],
  [% Fatais], [Indice Criticidade], [Segmento Critico].
- Ordene por [Indice Criticidade] decrescente; Top 15.
- Mapa ou barras por UF.
- Formatacao condicional: destaque "Critico" em vermelho.

## Boas praticas
- Nome de pagina claro (ex.: "P1 Causas e Tipos").
- Titulo de cada visual dizendo a pergunta que ele responde.
- Sempre acompanhe percentual com volume.
- Use o mesmo tema/cores em todas as paginas.

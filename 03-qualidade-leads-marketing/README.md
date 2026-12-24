# 03 · Qualidade de leads em campanhas de captação

**Dados 100% fictícios.** Três nichos genéricos (idiomas, saúde e bem-estar, agro), dois públicos e três criativos por nicho, jul–dez 2025. Nenhum cliente, marca ou especialista real.

## Pergunta de negócio
Qual combinação de público e criativo traz lead bom, e não apenas lead barato?

## Indicadores do painel
CPM, CTR, taxa de carregamento da página (visitas ÷ cliques), taxa de conversão da página (leads ÷ visitas), **CPL** e **CPL qualificado** (investimento ÷ leads com nota ≥ 70).

## Nota de qualidade do lead (0 a 100)
Soma ponderada de três critérios: faixa de renda, fit de perfil e intenção. **Os pesos mudam por nicho**, porque "lead bom" depende do público. Por exemplo, em saúde e bem-estar a renda pesa mais, e em agro pesa mais o fit de perfil. Classificação: A (≥ 70), B (50 a 69) e C (< 50). Esta metodologia é um exemplo didático e deve ser calibrada com vendas reais em um caso de uso verdadeiro.

## O que os dados mostram
- O nicho de saúde e bem-estar tem o CPL mais alto, mas **50% dos leads são nota A**, contra cerca de 25% nos outros. O CPL sozinho engana.
- O **vídeo depoimento** tem o menor CPL qualificado nos três nichos.
- O público **lookalike de compradores** reduz o CPL qualificado em cerca de 43% a 49% em relação a interesses amplos.
- O custo por lead qualificado varia de 1,8 a 4,6 vezes o CPL, conforme o nicho e o criativo. Decidir só pelo CPL leva a escalar o criativo errado.

## Páginas do relatório
| Página | Conteúdo |
|---|---|
| ![](imagens/01_visao_geral.png) | Visão geral: investimento, CPL, CPL qualificado, cartão de qualidade por nicho, público, evolução mensal |
| ![](imagens/02_matriz_indicadores.png) | Matriz nicho > criativo: CPM, CTR, carregamento, conversão, CPL, CPL qualificado, nota média |
| ![](imagens/03_leads.png) | Leads individuais com maior nota (exemplo) |

## O que eu recomendaria
1. Passar a decidir por **CPL qualificado**, não por CPL.
2. Escalar **vídeo depoimento** com público **lookalike**: menor custo por lead bom em todos os nichos.
3. Em saúde e bem-estar, aceitar CPL maior, porque metade dos leads é nota A.
4. Revisar o carrossel em idiomas (CPL qualificado 38,17, o pior do nicho).

## Decisões e limitações
- A nota de qualidade é um **exemplo didático** (renda, fit e intenção com pesos por nicho). Em um caso real ela deveria ser calibrada com vendas.
- Usar renda como critério pode excluir público válido; num projeto real vale discutir isso com o negócio.
- Os dados são sintéticos: CPM, CTR e conversão foram sorteados dentro de faixas plausíveis, sem relação com nenhuma conta real.

> **Nota:** `dados/leads.csv` (5,8 MB) não está no repositório. Rode `python src/gerar_dados.py` para gerá-lo (semente fixa, o resultado é sempre o mesmo).

## Dicionário de dados
| Arquivo | Coluna | Significado |
|---|---|---|
| campanhas.csv | mes, nicho, publico, criativo | Chaves |
| | investimento, impressoes, cliques, visitas_pagina, leads | Funil (cliques ≥ visitas ≥ leads) |
| leads.csv | lead_id, faixa_renda, fit_perfil, intencao | Critérios da nota |
| | nota_qualidade | 0 a 100; A ≥ 70, B 50–69, C < 50 |

## Próximos passos
Incluir vendas fictícias por lead para calcular CAC e testar se a nota realmente prevê conversão.

## Versão em Power BI
Importar `campanhas.csv` e `leads.csv`, relacionar por mês, nicho, público e criativo, e criar um cartão de qualidade por nicho, além das medidas de CPL e CPL qualificado.

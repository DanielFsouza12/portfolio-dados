# 01 · Despesas de produção: orçado x realizado

**Dados 100% fictícios** de uma indústria inventada ("Indústria Alfa"): 2 unidades, 10 centros de custo, 5 classes de gasto, jan–dez 2025 (600 linhas de orçado/realizado e 2.715 lançamentos individuais).

## Pergunta de negócio
Onde e quando o gasto passou do orçamento, e o que merece ação da liderança?

## Como foi feito
1. `src/gerar_dados.py` cria orçado e realizado mensal por centro de custo e classe, mais os lançamentos. Alguns desvios foram plantados de propósito para dar história à análise.
2. `sql/consultas.sql` calcula % do orçado consumido por centro, top estouros (centro x classe), acumulado do ano (funções de janela) e a matriz unidade/centro x mês.
3. `src/analise.py` roda as consultas e monta um relatório de 4 páginas no estilo Power BI (filtros, cartões, colunas empilhadas, cascata, matriz com cores condicionais), usando `../comum/estilo_pbi.py`.

## O que os dados mostram
- No ano o realizado (R$ 22,5 Mi) ficou em 99,7% do orçado (R$ 22,6 Mi), sobra de R$ 72,1 mil. Isso esconde estouros localizados.
- **Manutenção Norte** consumiu 108,7% do orçado (R$ 240 mil acima), e o maior desvio vem de **Serviços externos: +28,4%**, com pico entre junho e agosto.
- **Linha 1** (102,9%), **Linha 5** (102,1%) e **Linha 4** (101,5%) também passaram do orçado.
- **Administrativo** (87,9%) e **Linha 3** (92,3%) sobraram verba. A economia de uns centros cobre o estouro de outros, por isso o total parece saudável.

## Páginas do relatório
| Página | Conteúdo |
|---|---|
| ![](imagens/01_visao_geral.png) | Visão geral: cartões, mensal orçado x realizado, % consumido por centro |
| ![](imagens/02_cascata.png) | Cascata: realizado → saldo por centro → orçado |
| ![](imagens/03_matriz_consumo.png) | Matriz unidade > centro x mês, com cores condicionais |
| ![](imagens/04_lancamentos.png) | Lançamentos individuais do centro mais estourado |

## O que eu recomendaria
1. Abrir uma revisão de **Serviços externos em Manutenção Norte** (contratos, escopo, paradas programadas). É o maior desvio isolado (R$ 274 mil acima do orçado nessa classe).
2. Criar alerta mensal quando um centro passa de **90% do orçado consumido** antes do fim do ano, em vez de olhar só o total.
3. Reavaliar o orçamento de Linha 1, 4 e 5, que estouraram pouco (1,5% a 2,9%) mas de forma recorrente.

## Decisões e limitações
- Os dados são sintéticos e os desvios foram **plantados** para dar história; não representam nenhuma empresa.
- Não há volume produzido, então não dá para separar "gastou mais" de "produziu mais".
- O orçamento tem sazonalidade, mas é simplificado (um fator por mês).
- Lançamentos de cada centro usam itens coerentes com a área (por exemplo, o Administrativo não compra vapor).

## Dicionário de dados
| Arquivo | Coluna | Significado |
|---|---|---|
| despesas_orcado_realizado.csv | mes, unidade, processo, centro_custo, classe | Chaves de análise |
| | orcado, realizado | R$ no mês, por centro e classe |
| lancamentos.csv | data, centro_custo, classe, item, valor | Cada compra ou gasto (soma = realizado) |

## Próximos passos
Adicionar volume produzido para calcular custo por unidade, e montar o .pbix com as medidas DAX acima.

## Versão em Power BI
Importar `dados/despesas_orcado_realizado.csv` e `dados/lancamentos.csv` e criar as medidas:
```DAX
Orçado = SUM(despesas[orcado])
Realizado = SUM(despesas[realizado])
Saldo = [Orçado] - [Realizado]
% Consumido = DIVIDE([Realizado], [Orçado])
```
(O arquivo .pbix não está no repositório; as imagens foram geradas em Python no mesmo layout.)

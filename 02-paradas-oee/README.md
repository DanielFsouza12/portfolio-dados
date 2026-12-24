# 02 · Paradas de linha e OEE

**Dados 100% fictícios**: 4 linhas, 2 turnos, 2025 (2.504 turnos e 7.697 eventos de parada).

## Pergunta de negócio
Quais causas de parada mais pesam na disponibilidade e no OEE, e quais linhas e turnos pedem atenção?

## Método
- Só entram paradas **não planejadas** (quebra, setup, falta de material etc.). Paradas planejadas, como manutenção preventiva programada, ficam fora do tempo planejado e não pesam na disponibilidade.
- **OEE = disponibilidade × performance × qualidade**, calculado por turno e agregado por linha e mês.
- Pareto das causas (minutos e % acumulado) com função de janela em SQL.
- Comparação por linha e turno.

## O que os dados mostram
- **Quebra mecânica e setup/troca de produto** somam cerca de 47% do tempo parado, e as 4 maiores causas passam de 74%.
- A **Linha C** tem o menor OEE do ano, com o pior resultado no 2º turno, e é onde o primeiro plano de ação rende mais.
- O OEE mensal fica estável, em torno de 76%, abaixo da referência de 85%. A melhoria precisa vir de atacar causas, não de esperar sazonalidade.

## Páginas do relatório
| Página | Conteúdo |
|---|---|
| ![](imagens/01_visao_geral.png) | Visão geral: OEE, disponibilidade, performance, qualidade, OEE mensal por linha, Pareto de causas |
| ![](imagens/02_causas.png) | Pareto com % acumulado, divisão por linha e turno, minutos parados por dia |
| ![](imagens/03_matriz_disponibilidade.png) | Matriz linha > turno x mês, com cores condicionais |
| ![](imagens/04_eventos.png) | Eventos de parada (exemplo: Linha C em dezembro) |

## O que eu recomendaria
1. Atacar **setup / troca de produto** (21,6% do tempo parado) com padronização de trocas (SMED), começando pela linha que concentra mais horas paradas (Linha C, 33% do total).
2. Plano de manutenção para **quebra mecânica** (25,8%). O peso dessa causa é parecido em todas as linhas (25% a 27%), então o ganho vem do plano geral, não de uma linha só.
3. Investigar o **2º turno da Linha C** (disponibilidade 79,8%): passagem de turno, equipe e abastecimento.
4. Tratar **falta de material** (14,9%) como problema de planejamento, não de produção.

## Decisões e limitações
- OEE de referência de **85%** é a meta usada na literatura como "classe mundial"; não é a meta de nenhuma empresa específica.
- Performance e qualidade são geradas aleatoriamente em torno de 90% e 97,5%; só a disponibilidade tem história planejada (Linha C pior, turno 2 pior).
- Cada turno tem 480 minutos planejados, 313 dias no ano (sem domingos).

## Dicionário de dados
| Arquivo | Coluna | Significado |
|---|---|---|
| producao_turno.csv | data, linha, turno | Chave do turno |
| | tempo_planejado_min, tempo_parado_min | Minutos planejados e parados |
| | performance, qualidade | Fatores do OEE (0 a 1) |
| paradas.csv | data, linha, turno, causa, minutos_parados | Cada evento de parada (soma por turno = tempo_parado_min) |

## Próximos passos
Incluir paradas planejadas e microparadas separadas, custo por minuto parado e uma página de plano de ação.

## Versão em Power BI
Importar `producao_turno.csv` e `paradas.csv`, relacionar por data, linha e turno, e criar medidas de disponibilidade, OEE e minutos parados. Páginas sugeridas: visão geral por linha, Pareto de causas e detalhe por turno.

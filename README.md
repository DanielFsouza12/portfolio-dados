# Daniel Silvano de Souza · Portfólio de Dados

Engenheiro de Produção com MBA em Análise de Dados e pós-graduação em Ciência de Dados e IA (em andamento). Uso Power BI, SQL e Python para transformar dados de operação e de marketing em decisões.

📍 Uberaba, MG · remoto ou híbrido · [LinkedIn](https://www.linkedin.com/in/eng-daniel/)

> **Todos os dados deste repositório são fictícios**, gerados por scripts Python com semente fixa, em cenários inventados. Nenhum dado, código, nome, marca ou layout de empresa ou cliente real foi usado.

## Em 30 segundos
| Projeto | Pergunta | Achado principal |
|---|---|---|
| [01 · Despesas de produção](01-despesas-producao) | Onde o gasto passou do orçamento? | O total fecha em 99,7% do orçado, mas Manutenção Norte consumiu 108,7%, puxada por serviços externos (+28,4%). |
| [02 · Paradas e OEE](02-paradas-oee) | O que mais derruba a disponibilidade? | Quebra e setup somam 47% das horas paradas; a Linha C, no 2º turno, tem a pior disponibilidade (79,8%). |
| [03 · Qualidade de leads](03-qualidade-leads-marketing) | Qual criativo traz lead bom, e não só barato? | O CPL qualificado é de 1,8 a 4,6 vezes o CPL; vídeo depoimento com público lookalike é o melhor nos três nichos. |

Cada projeto traz: pergunta de negócio, achados com números, recomendações, limitações, dicionário de dados, `sql/` com as consultas, `src/` com a geração e a análise, e `imagens/` com as páginas do relatório (estilo Power BI, geradas em Python por `comum/estilo_pbi.py`).

## Como rodar
```bash
pip install -r requirements.txt
python 01-despesas-producao/src/gerar_dados.py && python 01-despesas-producao/src/analise.py
```
(Troque a pasta para rodar os demais.)

## Em construção
Versões em Power BI (.pbix com dados fictícios) e novos projetos com SQL e Python.

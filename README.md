# Mortalidade por aspiração de alimentos e objetos em crianças de 1 a 9 anos no Brasil, 2000–2025

Dados e código do artigo *"Mortalidade por aspiração de alimentos e objetos em crianças de 1 a 9 anos no Brasil de 2000 a 2025: estudo de séries temporais"*, submetido à revista *Epidemiologia e Serviços de Saúde* (RESS).

## Conteúdo

| Pasta | O que tem |
|---|---|
| `data/brutos/` | Extrações do TabNet/DATASUS: óbitos do Sistema de Informações sobre Mortalidade (SIM) por CID-10 W78, W79 e W80, faixa etária, ano e região (1996–2025), características dos óbitos de 1 a 9 anos, e estimativas populacionais por idade simples (2000–2025) |
| `data/geo/` | Limites das Unidades da Federação (GeoJSON do repositório *click_that_hood*, da Code for Germany) usados no mapa |
| `scripts/` | Código em Python, numerado na ordem de execução |
| `resultados/tabelas/` | Tabela 1, Tabela 2 (joinpoint), Tabela S1 (taxas por UF) e a série anual nacional |
| `resultados/figuras/` | Figuras 1 e 2 em PDF (submissão) e PNG |

## Como reproduzir

Python 3.10 ou mais recente.

```bash
pip install -r requirements.txt
python scripts/01_extrair_tabnet.py      # opcional: refaz a extração do TabNet (precisa de internet)
python scripts/02_tendencia_joinpoint.py # Tabela 2
python scripts/03_tabela1_mapa.py        # Tabela 1, Tabela S1 e Figura 2
python scripts/04_figura1.py             # Figura 1
```

Os scripts 02 a 04 usam os arquivos já salvos em `data/brutos/`, que correspondem à extração feita em 11 de dezembro de 2026. Os dados de 2025 eram preliminares nessa data; uma nova extração pode trazer números um pouco diferentes para esse ano.

## Métodos em resumo

- Desfecho principal: óbitos com causa básica W79 (alimento) ou W80 (outros objetos) em crianças de 1 a 9 anos, por local de residência.
- Denominador: estimativas populacionais do Ministério da Saúde por idade simples.
- Tendência: regressão joinpoint log-linear (seleção do número de pontos de inflexão pelo critério de informação bayesiano; até 3 pontos para séries nacionais e 1 para macrorregiões; mínimo de 3 anos por segmento), com variação percentual anual (VPA) e variação percentual anual média (VPAM) e IC95%.
- Comparação do perfil dos óbitos entre 2000–2020 e 2021–2025: teste qui-quadrado.

## Ética

Dados públicos e agregados, sem identificação individual. Pesquisa dispensada de apreciação por comitê de ética (Resolução CNS nº 510/2016, art. 1º, parágrafo único, inciso V).

## Licença

- Código: MIT (arquivo `LICENSE`).
- Dados derivados e resultados: CC BY 4.0. Os dados originais são do DATASUS/Ministério da Saúde e de domínio público.

## Como citar

Veja `CITATION.cff`. Depois de arquivar no Zenodo, inclua aqui o DOI.

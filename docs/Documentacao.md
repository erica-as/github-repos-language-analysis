# Análise Comparativa de Repositórios GitHub por Linguagem de Programação

**Disciplina:** Laboratório de Experimentação de Software  
**Curso:** Engenharia de Software — PUC Minas  
**Professor:**  
**Avaliação:** LAB04 (Sprints S01 e S02)

---

## 1. Introdução

O ecossistema de desenvolvimento de software é composto por uma vasta diversidade de linguagens de programação, cada uma com características, comunidades e padrões de uso distintos. Plataformas como o GitHub concentram milhões de repositórios públicos e constituem uma rica fonte de dados para estudos empíricos sobre práticas de desenvolvimento.

Este trabalho investiga como repositórios escritos em diferentes linguagens de programação se comportam em termos de **popularidade**, **atividade** e **maturidade**, utilizando dados coletados via GitHub REST API. A análise busca identificar padrões e diferenças significativas entre as linguagens selecionadas, contribuindo para a compreensão do estado atual do desenvolvimento de software de código aberto.

---

## 2. Problema de Pesquisa

Com a crescente adoção de múltiplas linguagens de programação no desenvolvimento de software moderno, surge a necessidade de compreender empiricamente como cada linguagem se manifesta no ecossistema open source. Questões como engajamento da comunidade, taxa de contribuição e longevidade dos projetos são relevantes tanto para desenvolvedores que escolhem tecnologias quanto para organizações que avaliam a adoção de novas stacks.

**Problema central:** Existem diferenças mensuráveis entre repositórios GitHub escritos em JavaScript, TypeScript, Python e Go no que diz respeito à popularidade, atividade e maturidade dos projetos?

---

## 3. Linguagens Analisadas

As quatro linguagens foram selecionadas por representarem perfis distintos no ecossistema moderno de desenvolvimento:

| Linguagem | Paradigma principal | Domínio típico | Ano de criação |
|---|---|---|---|
| **JavaScript** | Multi-paradigma | Front-end, Back-end (Node.js), mobile | 1995 |
| **TypeScript** | Tipagem estática sobre JS | Front-end, Back-end, grandes projetos | 2012 |
| **Python** | Multi-paradigma | Ciência de dados, IA/ML, automação, web | 1991 |
| **Go** | Imperativo, concorrente | Infraestrutura, cloud, microserviços | 2009 |

Essa seleção abrange linguagens de diferentes gerações, com diferentes filosofias de design, permitindo comparações relevantes e contrastantes.

---

## 4. GQM — Goal, Question, Metric

### Goal (Objetivo)

> **Analisar** repositórios públicos do GitHub  
> **Com o propósito de** comparar  
> **Com respeito a** popularidade, atividade e maturidade  
> **Do ponto de vista de** pesquisadores e desenvolvedores  
> **No contexto de** projetos open source nas linguagens JavaScript, TypeScript, Python e Go

---

### Questions e Metrics

#### RQ1 — Popularidade
**Repositórios de quais linguagens tendem a ser mais populares?**

| Métrica | Descrição | Justificativa |
|---|---|---|
| `stars` | Número de estrelas do repositório | Indicador direto de reconhecimento e interesse da comunidade |
| `forks` | Número de forks do repositório | Indica reutilização e base para contribuições externas |

> **Medida de tendência central adotada:** Mediana — justificada pela distribuição altamente assimétrica de stars (poucos repositórios concentram a maioria das estrelas), tornando a média sensível a outliers.

---

#### RQ2 — Atividade
**Repositórios de quais linguagens apresentam maior nível de atividade?**

| Métrica | Descrição | Justificativa |
|---|---|---|
| `open_issues` | Número de issues abertas | Proxy para demanda ativa de manutenção e engajamento da comunidade |

> **Medida de tendência central adotada:** Mediana — pela mesma razão de RQ1; projetos muito grandes podem distorcer a média de issues.

---

#### RQ3 — Maturidade *(prevista para Sprint S03)*
**Repositórios de quais linguagens são mais maduros?**

| Métrica | Descrição | Justificativa |
|---|---|---|
| `age_days` | Idade do repositório em dias desde a criação | Representa o tempo de vida do projeto |
| `age_years` | Derivada de `age_days` (÷ 365) | Facilita a leitura e interpretação |

> **Medida de tendência central adotada:** Mediana.

---

## 5. Dataset

### 5.1 Fonte dos dados

Os dados são coletados via **GitHub REST API v3** (endpoint `/search/repositories`), filtrando os repositórios mais populares (ordenados por número de stars) para cada linguagem analisada.

### 5.2 Critérios de seleção

- Repositórios com no mínimo **100 stars**
- Excluídos repositórios que são forks de outros projetos (`is_fork = false`)
- Coletados os **100 repositórios mais populares** por linguagem
- Total esperado: **~400 repositórios**

### 5.3 Atributos coletados

| Atributo | Tipo | Descrição |
|---|---|---|
| `name` | string | Nome completo (`owner/repo`) |
| `language` | string | Linguagem principal do repositório |
| `stars` | inteiro | Número de estrelas |
| `forks` | inteiro | Número de forks |
| `open_issues` | inteiro | Issues abertas no momento da coleta |
| `watchers` | inteiro | Número de watchers |
| `size_kb` | inteiro | Tamanho do repositório em KB |
| `created_at` | datetime | Data de criação |
| `updated_at` | datetime | Data da última atualização |
| `age_days` | inteiro | Idade calculada em dias |
| `license` | string | Licença SPDX (ex: MIT, Apache-2.0) |
| `topics` | string | Tags/tópicos associados |

### 5.4 Período de coleta

Os dados são coletados em um único snapshot (coleta pontual), representando o estado dos repositórios no momento da execução do script. Isso implica que métricas como `stars` e `open_issues` refletem o estado atual e não uma série histórica.

---

## 6. Metodologia

1. **Coleta:** script Python (`scripts/collect.py`) realiza chamadas à GitHub API com autenticação via token pessoal, respeitando os limites de taxa (*rate limit*).
2. **Armazenamento:** dados salvos em `data/repos.csv`.
3. **Análise exploratória:** estatísticas descritivas (mediana, distribuição, outliers) calculadas com `pandas`.
4. **Visualização:** dashboard interativo desenvolvido com **Streamlit** e **Plotly**, organizado em duas seções — caracterização do dataset (S01) e questões de pesquisa (S02).

---

## 7. Limitações

- A coleta via `/search/repositories` retorna no máximo 100 resultados por consulta, limitando o tamanho do dataset por linguagem.
- O número de `open_issues` no GitHub inclui também *pull requests* abertos, o que pode inflar levemente esse indicador.
- A coleta é um snapshot estático — variações temporais não são capturadas.
- Repositórios muito populares com múltiplas linguagens são classificados apenas pela linguagem principal detectada pelo GitHub.

---

## 8. Sprints e Entregas

| Sprint | Conteúdo | Pontos |
|---|---|---|
| **S01** | Caracterização do dataset (distribuição por linguagem, stars, idade) | 5 pts |
| **S02** | Visualizações para RQ1 (popularidade) e RQ2 (atividade) | 5 pts |
| **S03** | Dashboard final + artigo TIS6 atualizado (inclui RQ3 — maturidade) | 10 pts |

**Total: 20 pontos**

---

## 9. Repositório

**Nome:** `github-repos-language-analysis`  
**Estrutura:**

```
github-repos-language-analysis/
├── data/
│   └── repos.csv
├── dashboard/
│   └── app.py
├── scripts/
│   ├── collect.py
├── requirements.txt
└── README.md
```

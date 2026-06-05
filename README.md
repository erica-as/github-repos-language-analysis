# github-repos-language-analysis

Análise comparativa de repositórios do GitHub por linguagem de programação.  
Projeto desenvolvido para o **LAB04** da disciplina *Laboratório de Experimentação de Software* — PUC Minas.

## Linguagens analisadas
JavaScript · TypeScript · Python · Go

## Dimensões de análise
| Dimensão | Métricas |
|---|---|
| Popularidade | Stars, Forks |
| Atividade | Issues abertas |
| Maturidade | Idade do repositório (dias/anos) |

## Research Questions
- **RQ1:** Repositórios de quais linguagens tendem a ser mais populares (stars e forks)?
- **RQ2:** Repositórios de quais linguagens apresentam maior nível de atividade (issues abertas)?

## Estrutura do projeto
```
github-repos-language-analysis/
├── data/
│   └── repos.csv                  # dataset coletado
├── dashboard/
│   └── app.py                     # dashboard Streamlit (S01 + S02)
├── scripts/
│   ├── collect.py                 # coleta via GitHub API
├── requirements.txt
└── README.md
```

## Como executar

### 1. Instalar dependências
```bash
pip install -r requirements.txt
```

### 2a. Coletar dados reais (recomendado)
Gere um token em https://github.com/settings/tokens (sem escopos necessários para repos públicos).
```bash
export GITHUB_TOKEN=ghp_seu_token_aqui
python scripts/collect.py
```

### 2b. Gerar dados de exemplo (sem token)
```bash
python scripts/generate_sample_data.py
```

### 3. Executar o dashboard
```bash
streamlit run dashboard/app.py
```
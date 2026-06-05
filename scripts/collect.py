import os
import time
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# ── Configurações ────────────────────────────────────────────────────────────
LANGUAGES   = ["JavaScript", "TypeScript", "Python", "Go"]
REPOS_PER_LANG = 100          # máx 100 por chamada (GitHub limita a 100/página)
MIN_STARS   = 100             # filtra ruído
OUTPUT_PATH = "data/repos.csv"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}
token = os.getenv("GITHUB_TOKEN")
if token:
    HEADERS["Authorization"] = f"Bearer {token}"
else:
    print("⚠️  GITHUB_TOKEN não definido — limite de 10 req/min sem autenticação.")


# ── Funções ──────────────────────────────────────────────────────────────────
def fetch_repos(language: str, n: int = REPOS_PER_LANG) -> list[dict]:
    """Busca os N repositórios mais populares para uma linguagem."""
    url = "https://api.github.com/search/repositories"
    params = {
        "q":        f"language:{language} stars:>={MIN_STARS}",
        "sort":     "stars",
        "order":    "desc",
        "per_page": min(n, 100),
        "page":     1,
    }
    resp = requests.get(url, headers=HEADERS, params=params, timeout=15)
    resp.raise_for_status()
    return resp.json().get("items", [])


def parse_repo(item: dict, language: str) -> dict:
    """Extrai apenas os campos relevantes de um repositório."""
    created = item.get("created_at", "")
    age_days = None
    if created:
        delta = datetime.utcnow() - datetime.fromisoformat(created.replace("Z", ""))
        age_days = delta.days

    return {
        "name":           item["full_name"],
        "language":       language,
        "stars":          item.get("stargazers_count", 0),
        "forks":          item.get("forks_count", 0),
        "open_issues":    item.get("open_issues_count", 0),
        "watchers":       item.get("watchers_count", 0),
        "size_kb":        item.get("size", 0),
        "created_at":     created,
        "updated_at":     item.get("updated_at", ""),
        "age_days":       age_days,
        "has_wiki":       item.get("has_wiki", False),
        "has_projects":   item.get("has_projects", False),
        "is_fork":        item.get("fork", False),
        "default_branch": item.get("default_branch", ""),
        "license":        (item.get("license") or {}).get("spdx_id", None),
        "topics":         ",".join(item.get("topics", [])),
        "url":            item.get("html_url", ""),
    }


# ── Main ─────────────────────────────────────────────────────────────────────
def main():
    os.makedirs("data", exist_ok=True)
    all_repos = []

    for lang in LANGUAGES:
        print(f"🔍 Coletando repositórios — {lang} ...", end=" ", flush=True)
        try:
            items = fetch_repos(lang)
            repos = [parse_repo(item, lang) for item in items if not item.get("fork")]
            all_repos.extend(repos)
            print(f"{len(repos)} repositórios coletados.")
        except requests.HTTPError as e:
            print(f"ERRO: {e}")
        time.sleep(2)   # respeita rate limit

    df = pd.DataFrame(all_repos)
    df.drop_duplicates(subset="name", inplace=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"\n✅ Dataset salvo em '{OUTPUT_PATH}' ({len(df)} repositórios no total).")
    print(df.groupby("language").size().to_string())


if __name__ == "__main__":
    main()

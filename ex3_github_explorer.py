import requests
import json
from datetime import datetime

BASE_URL = "https://api.github.com"
TIMEOUT  = 10
ARQUIVO  = "github_resultados.json"

resultados_salvos = {}


def requisicao(endpoint):
    url = f"{BASE_URL}{endpoint}"
    try:
        resposta = requests.get(
            url,
            timeout=TIMEOUT,
            headers={"Accept": "application/vnd.github+json"}
        )

        if resposta.status_code == 403:
            limite = resposta.headers.get("X-RateLimit-Remaining", "?")
            reset  = resposta.headers.get("X-RateLimit-Reset", "?")
            if reset != "?":
                reset = datetime.fromtimestamp(int(reset)).strftime("%H:%M:%S")
            print(f"  Limite de requisições atingido.")
            print(f"  Requisições restantes: {limite} | Reset às: {reset}")
            return None

        if resposta.status_code == 404:
            print("  Recurso não encontrado (404).")
            return None

        resposta.raise_for_status()
        return resposta.json()

    except requests.exceptions.ConnectionError:
        print("  Erro: sem conexão com a internet.")
        return None
    except requests.exceptions.Timeout:
        print(f"  Erro: servidor não respondeu em {TIMEOUT}s.")
        return None
    except requests.exceptions.HTTPError as e:
        print(f"  Erro HTTP: {e.response.status_code}")
        return None
    except requests.exceptions.RequestException as e:
        print(f"  Erro inesperado: {e}")
        return None


def buscar_usuario(username):
    print(f"\n{'=' * 48}")
    dados = requisicao(f"/users/{username}")
    if not dados:
        return

    print(f"  Perfil: {username}")
    print(f"{'=' * 48}")
    print(f"  Nome:          {dados.get('name') or 'N/A'}")
    print(f"  Bio:           {dados.get('bio') or 'N/A'}")
    print(f"  Empresa:       {dados.get('company') or 'N/A'}")
    print(f"  Localização:   {dados.get('location') or 'N/A'}")
    print(f"  Repos públicos:{dados.get('public_repos', 0)}")
    print(f"  Seguidores:    {dados.get('followers', 0)}")
    print(f"  Seguindo:      {dados.get('following', 0)}")

    resultados_salvos[f"usuario_{username}"] = dados
    print(f"\n  Dados salvos em memória.")


def listar_repos(username):
    print(f"\n{'=' * 48}")
    dados = requisicao(f"/users/{username}/repos?per_page=10&sort=stars")
    if not dados:
        return

    print(f"  Repositórios de {username} (top 10 por estrelas)")
    print(f"{'=' * 48}")

    if not dados:
        print("  Nenhum repositório público encontrado.")
        return

    for i, repo in enumerate(dados, 1):
        nome      = repo.get("name", "N/A")
        estrelas  = repo.get("stargazers_count", 0)
        linguagem = repo.get("language") or "N/A"
        descricao = repo.get("description") or ""
        if len(descricao) > 40:
            descricao = descricao[:37] + "..."
        print(f"  {i:>2}. {nome:<25} ★ {estrelas:<8} ({linguagem})")
        if descricao:
            print(f"      {descricao}")

    resultados_salvos[f"repos_{username}"] = dados
    print(f"\n  {len(dados)} repositório(s) salvos em memória.")


def buscar_repo(owner, repo):
    print(f"\n{'=' * 48}")
    dados = requisicao(f"/repos/{owner}/{repo}")
    if not dados:
        return

    print(f"  Repositório: {owner}/{repo}")
    print(f"{'=' * 48}")
    print(f"  Descrição:   {dados.get('description') or 'N/A'}")
    print(f"  Linguagem:   {dados.get('language') or 'N/A'}")
    print(f"  Estrelas:    {dados.get('stargazers_count', 0)}")
    print(f"  Forks:       {dados.get('forks_count', 0)}")
    print(f"  Issues:      {dados.get('open_issues_count', 0)}")
    print(f"  Licença:     {(dados.get('license') or {}).get('name', 'N/A')}")
    print(f"  Criado em:   {dados.get('created_at', 'N/A')[:10]}")
    print(f"  Atualizado:  {dados.get('updated_at', 'N/A')[:10]}")
    print(f"  URL:         {dados.get('html_url', 'N/A')}")

    resultados_salvos[f"repo_{owner}_{repo}"] = dados
    print(f"\n  Dados salvos em memória.")


def salvar_json():
    if not resultados_salvos:
        print("\n  Nenhum dado em memória para salvar.")
        return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    resultados_salvos["_exportado_em"] = timestamp

    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(resultados_salvos, f, indent=2, ensure_ascii=False)

    print(f"\n  {len(resultados_salvos) - 1} conjunto(s) salvos em '{ARQUIVO}'.")


def exibir_menu():
    print(f"\n{'=' * 48}")
    print("       EXPLORADOR DA API DO GITHUB")
    print(f"{'=' * 48}")
    print("  1. Buscar informações de um usuário")
    print("  2. Listar repositórios de um usuário")
    print("  3. Buscar detalhes de um repositório")
    print("  4. Salvar todos os resultados em JSON")
    print("  0. Sair")
    print(f"{'=' * 48}")


def main():
    while True:
        exibir_menu()

        try:
            opcao = input("  Opção: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nEncerrando...")
            break

        if opcao == "1":
            username = input("  Usuário GitHub: ").strip()
            if username:
                buscar_usuario(username)
            else:
                print("  Nome de usuário inválido.")

        elif opcao == "2":
            username = input("  Usuário GitHub: ").strip()
            if username:
                listar_repos(username)
            else:
                print("  Nome de usuário inválido.")

        elif opcao == "3":
            owner = input("  Dono do repositório: ").strip()
            repo  = input("  Nome do repositório: ").strip()
            if owner and repo:
                buscar_repo(owner, repo)
            else:
                print("  Dados inválidos.")

        elif opcao == "4":
            salvar_json()

        elif opcao == "0":
            print("\n  Saindo...")
            break

        else:
            print("\n  Opção inválida. Tente novamente.")


main()

import requests
import json
import time
from datetime import datetime

sites = [
    {"nome": "Google",      "url": "https://www.google.com"},
    {"nome": "GitHub",      "url": "https://api.github.com"},
    {"nome": "HTTPBin",     "url": "https://httpbin.org/get"},
    {"nome": "Inexistente", "url": "https://site-que-nao-existe-xyz.com"},
    {"nome": "Lento",       "url": "https://httpbin.org/delay/5"},
]

TIMEOUT       = 3
INTERVALO     = 30
ARQUIVO_JSON  = "historico_monitoramento.json"


def carregar_historico():
    try:
        with open(ARQUIVO_JSON, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def salvar_historico(historico):
    with open(ARQUIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(historico, f, indent=2, ensure_ascii=False)


def verificar_site(site):
    nome = site["nome"]
    url  = site["url"]
    hora = datetime.now().strftime("%H:%M:%S")

    try:
        inicio  = time.time()
        resposta = requests.get(url, timeout=TIMEOUT)
        ms      = int((time.time() - inicio) * 1000)

        return {
            "hora":       hora,
            "nome":       nome,
            "url":        url,
            "status":     "ONLINE",
            "codigo":     resposta.status_code,
            "tempo_ms":   ms,
            "erro":       None,
        }

    except requests.exceptions.ConnectionError:
        return {
            "hora":       hora,
            "nome":       nome,
            "url":        url,
            "status":     "OFFLINE",
            "codigo":     None,
            "tempo_ms":   None,
            "erro":       "ConnectionError",
        }

    except requests.exceptions.Timeout:
        return {
            "hora":       hora,
            "nome":       nome,
            "url":        url,
            "status":     "OFFLINE",
            "codigo":     None,
            "tempo_ms":   None,
            "erro":       f"Timeout: {TIMEOUT}s",
        }

    except requests.exceptions.RequestException as e:
        return {
            "hora":       hora,
            "nome":       nome,
            "url":        url,
            "status":     "OFFLINE",
            "codigo":     None,
            "tempo_ms":   None,
            "erro":       str(e),
        }


def exibir_resultado(r, status_anterior):
    codigo = str(r["codigo"]) if r["codigo"] else "---"
    tempo  = f"{r['tempo_ms']}ms" if r["tempo_ms"] else "---"
    erro   = f" ({r['erro']})" if r["erro"] else ""

    linha = (
        f"[{r['hora']}] "
        f"{r['nome']:<14} "
        f"{codigo:>4}  "
        f"{tempo:>7}  "
        f"{r['status']}"
        f"{erro}"
    )
    print(linha)

    if status_anterior and status_anterior != r["status"]:
        if r["status"] == "OFFLINE":
            print(f"  ⚠️  ALERTA: {r['nome']} ficou OFFLINE!")
        else:
            print(f"  ✅  {r['nome']} voltou a ficar ONLINE.")


def executar_ciclo(historico, status_anterior):
    print(f"\n{'=' * 55}")
    print(f"  Verificação: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'=' * 55}")

    for site in sites:
        resultado = verificar_site(site)
        nome      = resultado["nome"]

        anterior = status_anterior.get(nome)
        exibir_resultado(resultado, anterior)

        status_anterior[nome] = resultado["status"]

        if nome not in historico:
            historico[nome] = []
        historico[nome].append(resultado)

    salvar_historico(historico)
    return status_anterior


def main():
    print("=" * 55)
    print("         MONITOR DE WEBSITES")
    print(f"  Intervalo: {INTERVALO}s  |  Timeout: {TIMEOUT}s")
    print("  Pressione Ctrl+C para encerrar.")
    print("=" * 55)

    historico      = carregar_historico()
    status_anterior = {}

    try:
        while True:
            status_anterior = executar_ciclo(historico, status_anterior)
            print(f"\n  Próxima verificação em {INTERVALO}s...")
            time.sleep(INTERVALO)

    except KeyboardInterrupt:
        print("\n\nMonitoramento encerrado pelo usuário.")
        print(f"Histórico salvo em: {ARQUIVO_JSON}")


main()

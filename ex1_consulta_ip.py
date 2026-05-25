import urllib.request
import json
import ipaddress


def is_internal_ip(ip: str) -> bool:
    """Verifica se o IP é interno (privado/loopback/link-local)."""
    try:
        addr = ipaddress.ip_address(ip)
        return addr.is_private or addr.is_loopback or addr.is_link_local
    except ValueError:
        return False


def consultar_ip(ip: str) -> dict:
    """Consulta informações de um IP usando a API do ipinfo.io."""
    url = f"https://ipinfo.io/{ip}/json"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            return {"ip": ip, "status": "ok", "data": data}
    except Exception as e:
        return {"ip": ip, "status": "erro", "erro": str(e)}


def gerar_relatorio(ips: list[str]) -> None:
    """Gera o relatório completo de todos os IPs."""
    resultados = []
    total_externos = 0
    total_internos = 0
    total_erros = 0

    print("\n=== Relatório de IPs ===\n")

    for ip in ips:

        if is_internal_ip(ip):
            tipo = "INTERNO"
            total_internos += 1
            print(f"IP: {ip}")
            print(f"  Cidade:  N/A (IP privado/interno)")
            print(f"  Região:  N/A")
            print(f"  País:    N/A")
            print(f"  Org:     N/A")
            print(f"  Tipo:    {tipo}")
            print()
            resultados.append({"ip": ip, "tipo": tipo})
            continue

        resultado = consultar_ip(ip)

        if resultado["status"] == "erro":
            total_erros += 1
            print(f"IP: {ip}")
            print(f"  Erro na consulta: {resultado['erro']}")
            print(f"  Tipo: ERRO")
            print()
            resultados.append({"ip": ip, "tipo": "ERRO"})
            continue

        data = resultado["data"]
        cidade = data.get("city", "N/A")
        regiao = data.get("region", "N/A")
        pais = data.get("country", "N/A")
        org = data.get("org", "N/A")

        privacy = data.get("privacy", {})
        is_vpn = (
            privacy.get("vpn", False)
            or privacy.get("proxy", False)
            or privacy.get("tor", False)
        )
        vpn_str = " [VPN/Proxy/Tor]" if is_vpn else ""

        tipo = "EXTERNO"
        total_externos += 1

        print(f"IP: {ip}{vpn_str}")
        print(f"  Cidade:  {cidade}")
        print(f"  Região:  {regiao}")
        print(f"  País:    {pais}")
        print(f"  Org:     {org}")
        print(f"  Tipo:    {tipo}")
        print()

        resultados.append({
            "ip": ip,
            "cidade": cidade,
            "regiao": regiao,
            "pais": pais,
            "org": org,
            "tipo": tipo,
            "vpn_proxy": is_vpn,
        })

    print("=== Resumo ===")
    print(f"Total de IPs consultados: {len(ips)}")
    print(f"Externos:                 {total_externos}")
    print(f"Internos:                 {total_internos}")
    print(f"Erros de consulta:        {total_erros}")


ips = [
    "8.8.8.8",          
    "1.1.1.1",          
    "185.220.101.1",    
    "208.67.222.222",   
    "91.240.118.172",   
]

if __name__ == "__main__":
    gerar_relatorio(ips)

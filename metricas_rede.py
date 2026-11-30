import datetime
import json
import re
import socket
import time
from runner_windows import RunnerWindows


def coletar_dados_fixos(id_sessao, interface_alvo, destino="8.8.8.8"):
  adaptadores_raw = RunnerWindows.run_ps(
      "Get-NetAdapter | Where-Object {$_.Status -eq 'Up'} | "
      "Select-Object Name, InterfaceDescription, MacAddress, LinkSpeed, Status"
      " | ConvertTo-Json"
  )
  ip_config_raw = RunnerWindows.run_cmd(["ipconfig", "/all"])
  rotas_raw = RunnerWindows.run_cmd(["route", "print", "-4"])
  tracert_raw = RunnerWindows.run_cmd(
      ["tracert", "-d", "-w", "1000", destino], timeout=40
  )

  try:
    adaptadores = json.loads(adaptadores_raw) if adaptadores_raw else []
  except json.JSONDecodeError:
    adaptadores = adaptadores_raw

  return {
      "id_sessao": id_sessao,
      "inicio_iso": datetime.datetime.now().isoformat(),
      "interface_monitorada": interface_alvo,
      "destino_alvo": destino,
      "adaptadores_ativos": adaptadores,
      "ipconfig_all": ip_config_raw,
      "rotas_ipv4": rotas_raw,
      "tracert_inicial": tracert_raw,
  }


def medir_ping(destino, count=4):
  out = RunnerWindows.run_cmd(
      ["ping", "-n", str(count), "-w", "1000", destino], timeout=15
  )

  tempos = [float(x) for x in re.findall(r"tempo[=<](\d+)\s*ms", out, re.IGNORECASE)]
  if not tempos:
    tempos = [
        float(x) for x in re.findall(r"time[=<](\d+)\s*ms", out, re.IGNORECASE)
    ]

  perda_match = re.search(r"\((\d+)%\s*(?:de\s*)?perda", out, re.IGNORECASE)
  if not perda_match:
    perda_match = re.search(r"\((\d+)%\s*loss", out, re.IGNORECASE)

  perda_pct = float(perda_match.group(1)) if perda_match else (
      100.0 if not tempos else 0.0
  )

  if not tempos:
    return None, None, perda_pct

  media = sum(tempos) / len(tempos)
  jitter = (
      sum(abs(tempos[i] - tempos[i - 1]) for i in range(1, len(tempos)))
      / (len(tempos) - 1)
      if len(tempos) > 1
      else 0.0
  )
  return round(media, 2), round(jitter, 2), perda_pct


def medir_dns(host):
  t0 = time.perf_counter()
  try:
    socket.getaddrinfo(host, None)
    return round((time.perf_counter() - t0) * 1000, 2)
  except socket.gaierror:
    return None
import socket


def descobrir_ip_por_dns(dns_host):
  if not isinstance(dns_host, str) or not dns_host.strip():
    return None, "DNS informado esta vazio ou invalido."

  host = dns_host.strip()
  ultimo_erro = f"Nao foi possivel resolver IP para o DNS '{host}'."

  for familia in (socket.AF_INET, socket.AF_UNSPEC):
    try:
      infos = socket.getaddrinfo(host, None, familia, socket.SOCK_STREAM)
      if infos and infos[0][4]:
        return infos[0][4][0], None
    except socket.gaierror as exc:
      ultimo_erro = f"Falha na resolucao DNS de '{host}': {exc}"
      continue
    except OSError as exc:
      ultimo_erro = f"Erro de sistema/rede ao consultar DNS de '{host}': {exc}"
      continue

  return None, ultimo_erro


def descobrir_dns_por_ip(ip):
  if not isinstance(ip, str) or not ip.strip():
    return None, "IP informado esta vazio ou invalido."

  endereco = ip.strip()

  try:
    socket.inet_aton(endereco)
  except OSError:
    return None, f"Endereco IPv4 invalido: '{endereco}'."

  try:
    nome_host, _, _ = socket.gethostbyaddr(endereco)
    if nome_host:
      return nome_host, None
    return None, f"Nenhum nome DNS encontrado para o IP '{endereco}'."
  except socket.herror as exc:
    return None, f"Nao foi encontrado DNS para o IP '{endereco}': {exc}"
  except (socket.gaierror, OSError) as exc:
    return None, f"Falha ao consultar DNS para o IP '{endereco}': {exc}"


def _validar_ipv4(ip):
  if not isinstance(ip, str) or not ip.strip():
    return None, "IP informado esta vazio ou invalido."
  endereco = ip.strip()
  try:
    socket.inet_aton(endereco)
    return endereco, None
  except OSError:
    return None, f"Endereco IPv4 invalido: '{endereco}'."


def resolver_e_validar_alvo(ip_informado=None, dns_informado=None):
  resultado = {
      "ip": None,
      "dns": None,
      "erro_dns": None,
      "erro_ip": None,
  }

  tem_ip = isinstance(ip_informado, str) and bool(ip_informado.strip())
  tem_dns = isinstance(dns_informado, str) and bool(dns_informado.strip())

  if not tem_ip and not tem_dns:
    resultado["erro_ip"] = "Nenhum IP ou DNS foi informado."
    return resultado

  # Caso 1: informou apenas IP
  if tem_ip and not tem_dns:
    ip_valido, erro_val = _validar_ipv4(ip_informado)
    if not ip_valido:
      resultado["erro_ip"] = erro_val
      return resultado

    dns_encontrado, erro_rev = descobrir_dns_por_ip(ip_valido)
    resultado["ip"] = ip_valido

    if dns_encontrado:
      resultado["dns"] = dns_encontrado
    else:
      resultado["dns"] = None
      resultado["erro_dns"] = (
          f"{erro_rev} Testes com DNS nao serao executados."
      )

    return resultado

  # Caso 2: informou apenas DNS
  if tem_dns and not tem_ip:
    dns_limpo = dns_informado.strip()
    ip_encontrado, erro_dir = descobrir_ip_por_dns(dns_limpo)

    if not ip_encontrado:
      resultado["erro_ip"] = (
          erro_dir or f"Nao foi possivel encontrar IP para o DNS '{dns_limpo}'."
      )
      return resultado

    resultado["ip"] = ip_encontrado
    resultado["dns"] = dns_limpo
    return resultado

  # Caso 3: informou IP e DNS ao mesmo tempo
  ip_valido, erro_val = _validar_ipv4(ip_informado)
  if not ip_valido:
    resultado["erro_ip"] = erro_val
    return resultado

  dns_limpo = dns_informado.strip()

  ip_do_dns, erro_dir = descobrir_ip_por_dns(dns_limpo)
  if not ip_do_dns:
    resultado["erro_ip"] = (
        erro_dir or f"Nao foi possivel encontrar IP para o DNS '{dns_limpo}'."
    )
    return resultado

  if ip_do_dns != ip_valido:
    resultado["erro_ip"] = (
        f"O IP '{ip_valido}' nao corresponde ao IP '{ip_do_dns}' retornado"
        f" pelo DNS '{dns_limpo}'."
    )
    return resultado

  dns_do_ip, _ = descobrir_dns_por_ip(ip_valido)
  if dns_do_ip and dns_do_ip.lower() != dns_limpo.lower():
    resultado["erro_ip"] = (
        f"O IP '{ip_valido}' nao corresponde ao DNS '{dns_limpo}' (DNS"
        f" encontrado para o IP: '{dns_do_ip}')."
    )
    return resultado

  resultado["ip"] = ip_valido
  resultado["dns"] = dns_limpo
  return resultado
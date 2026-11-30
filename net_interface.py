import json
import re
from runner_windows import RunnerWindows


def _parse_mbps(texto):
  if not texto or not isinstance(texto, str):
    return None
  s = texto.strip().lower()
  m = re.search(r"([\d.,]+)\s*(gbps|mbps|kbps|bps)", s)
  if not m:
    return None
  val = float(m.group(1).replace(",", "."))
  unidade = m.group(2)
  if unidade == "gbps":
    return val * 1000.0
  if unidade == "mbps":
    return val
  if unidade == "kbps":
    return val / 1000.0
  if unidade == "bps":
    return val / 1_000_000.0
  return None


def listar_interfaces_rede(apenas_ativas=False):
  filtro = " | Where-Object {$_.Status -eq 'Up'}" if apenas_ativas else ""
  ps_cmd = (
      f"Get-NetAdapter{filtro} | "
      "Select-Object Name, InterfaceDescription, Status, LinkSpeed | "
      "ConvertTo-Json"
  )
  raw = RunnerWindows.run_ps(ps_cmd)
  if not raw:
    return []
  try:
    dados = json.loads(raw)
  except json.JSONDecodeError:
    return []
  return dados if isinstance(dados, list) else [dados]


def escolher_interface_interativa(apenas_ativas=False):
  interfaces = listar_interfaces_rede(apenas_ativas=apenas_ativas)
  if not interfaces:
    return None

  print("\nInterfaces de rede encontradas:")
  for idx, item in enumerate(interfaces, start=1):
    nome = item.get("Name", "")
    status = item.get("Status", "")
    link = item.get("LinkSpeed", "")
    desc = item.get("InterfaceDescription", "")
    print(f"  [{idx}] {nome} ({status} | {link}) - {desc}")

  escolha = input(
      "\nEscolha o numero da interface (Enter para a primeira): "
  ).strip()
  if not escolha:
    return interfaces[0].get("Name")

  if escolha.isdigit():
    pos = int(escolha) - 1
    if 0 <= pos < len(interfaces):
      return interfaces[pos].get("Name")

  return escolha


def comparar_velocidade_enlace(nome_interface):
  ps_script = f"""
    $ad = Get-NetAdapter -Name '{nome_interface}' -ErrorAction SilentlyContinue |
          Select-Object Name, InterfaceDescription, Status, LinkSpeed
    $sp = Get-NetAdapterAdvancedProperty -Name '{nome_interface}' -RegistryKeyword '*SpeedDuplex' -ErrorAction SilentlyContinue |
          Select-Object DisplayName, DisplayValue, ValidDisplayValues
    @{{
      adaptador = $ad
      speed_duplex = $sp
    }} | ConvertTo-Json -Depth 4
    """
  raw = RunnerWindows.run_ps(ps_script)
  if not raw:
    return None

  try:
    data = json.loads(raw)
  except json.JSONDecodeError:
    return None

  ad = data.get("adaptador") or {}
  sp = data.get("speed_duplex") or {}

  link_str = str(ad.get("LinkSpeed") or "")
  atual_mbps = _parse_mbps(link_str)

  max_suportada_mbps = None
  validas = sp.get("ValidDisplayValues") or []
  if isinstance(validas, str):
    validas = [validas]

  for opt in validas:
    val = _parse_mbps(str(opt))
    if val is not None and (
        max_suportada_mbps is None or val > max_suportada_mbps
    ):
      max_suportada_mbps = val

  if (
      atual_mbps is not None
      and max_suportada_mbps is not None
      and atual_mbps < (max_suportada_mbps * 0.5)
  ):
    return (
        f"Aviso de enlace: negociado {link_str} (suportado ate"
        f" {max_suportada_mbps:g} Mbps) em '{nome_interface}'."
    )

  return None


def ler_bytes_interface(nome_interface):
  cmd = (
      f"$s = Get-NetAdapterStatistics -Name '{nome_interface}' | "
      "Select-Object ReceivedBytes, SentBytes | ConvertTo-Json; $s"
  )
  out = RunnerWindows.run_ps(cmd)
  if not out:
    return None, None
  try:
    data = json.loads(out)
    return int(data["ReceivedBytes"]), int(data["SentBytes"])
  except (KeyError, ValueError, TypeError, json.JSONDecodeError):
    return None, None
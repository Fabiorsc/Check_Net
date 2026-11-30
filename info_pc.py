import datetime
import json
import os
from runner_windows import RunnerWindows


def _como_lista(valor):
  if not valor:
    return []
  return valor if isinstance(valor, list) else [valor]


def obter_info_sistema():
  ps_cmd = (
      "$cs = Get-CimInstance Win32_ComputerSystem; "
      "$os = Get-CimInstance Win32_OperatingSystem; "
      "[PSCustomObject]@{"
      "  NomeComputador = $cs.Name; "
      "  Dominio = $cs.Domain; "
      "  Fabricante = $cs.Manufacturer; "
      "  Modelo = $cs.Model; "
      "  SistemaOperacional = $os.Caption; "
      "  VersaoSO = $os.Version; "
      "  ArquiteturaSO = $os.OSArchitecture; "
      "  UltimoBoot = $os.LastBootUpTime.ToString('o')"
      "} | ConvertTo-Json"
  )
  raw = RunnerWindows.run_ps(ps_cmd)
  info = {}
  if raw:
    try:
      info = json.loads(raw)
    except json.JSONDecodeError:
      info = {}

  info["usuario"] = os.environ.get("USERNAME") or os.environ.get("USER")
  return info


def obter_info_cpu():
  ps_cmd = (
      "$cpus = Get-CimInstance Win32_Processor | "
      "Select-Object Name, NumberOfCores, NumberOfLogicalProcessors, "
      "MaxClockSpeed, LoadPercentage; "
      "@($cpus) | ConvertTo-Json"
  )
  raw = RunnerWindows.run_ps(ps_cmd)
  cpus = _como_lista(json.loads(raw)) if raw else []

  if not cpus:
    return {"processadores": [], "carga_pct": None}

  cargas = [
      c["LoadPercentage"]
      for c in cpus
      if isinstance(c.get("LoadPercentage"), (int, float))
  ]
  carga_pct = round(sum(cargas) / len(cargas), 1) if cargas else None

  return {
      "processadores": cpus,
      "nucleos_fisicos": sum(c.get("NumberOfCores") or 0 for c in cpus),
      "nucleos_logicos": sum(
          c.get("NumberOfLogicalProcessors") or 0 for c in cpus
      ),
      "carga_pct": carga_pct,
  }


def obter_info_memoria():
  ps_cmd = (
      "$os = Get-CimInstance Win32_OperatingSystem; "
      "$pentes = Get-CimInstance Win32_PhysicalMemory -ErrorAction SilentlyContinue | "
      "Select-Object BankLabel, DeviceLocator, Capacity, Speed, Manufacturer; "
      "[PSCustomObject]@{"
      "  TotalVisivelBytes = [int64]($os.TotalVisibleMemorySize * 1024); "
      "  LivreBytes = [int64]($os.FreePhysicalMemory * 1024); "
      "  Pentes = @($pentes)"
      "} | ConvertTo-Json -Depth 3"
  )
  raw = RunnerWindows.run_ps(ps_cmd)
  if not raw:
    return {}
  try:
    dados = json.loads(raw)
  except json.JSONDecodeError:
    return {}

  total_bytes = dados.get("TotalVisivelBytes")
  livre_bytes = dados.get("LivreBytes")
  if isinstance(total_bytes, (int, float)) and isinstance(
      livre_bytes, (int, float)
  ):
    total_int = int(total_bytes)
    livre_int = int(livre_bytes)
    usada_bytes = total_int - livre_int
    uso_pct = round((usada_bytes / total_int) * 100, 1) if total_int > 0 else None
    dados["TotalVisivelBytes"] = total_int
    dados["LivreBytes"] = livre_int
    dados["UsadaBytes"] = usada_bytes
    dados["UsoPct"] = uso_pct

  pentes = _como_lista(dados.get("Pentes"))
  for p in pentes:
    cap = p.get("Capacity")
    if isinstance(cap, (int, float)):
      p["Capacity"] = int(cap)

  dados["Pentes"] = pentes
  return dados


def obter_info_discos():
  ps_cmd = (
      "$vols = Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3' | "
      "Select-Object DeviceID, VolumeName, FileSystem, "
      "@{N='TamanhoBytes';E={[int64]$_.Size}}, "
      "@{N='LivreBytes';E={[int64]$_.FreeSpace}}; "
      "$fisicos = Get-CimInstance Win32_DiskDrive -ErrorAction SilentlyContinue | "
      "Select-Object Model, MediaType, InterfaceType, "
      "@{N='TamanhoBytes';E={[int64]$_.Size}}; "
      "[PSCustomObject]@{"
      "  Volumes = @($vols); "
      "  DiscosFisicos = @($fisicos)"
      "} | ConvertTo-Json -Depth 3"
  )
  raw = RunnerWindows.run_ps(ps_cmd)
  if not raw:
    return {"volumes": [], "discos_fisicos": []}
  try:
    dados = json.loads(raw)
  except json.JSONDecodeError:
    return {"volumes": [], "discos_fisicos": []}

  volumes = _como_lista(dados.get("Volumes"))
  for v in volumes:
    tam = v.get("TamanhoBytes")
    liv = v.get("LivreBytes")
    if isinstance(tam, (int, float)):
      v["TamanhoBytes"] = int(tam)
    if isinstance(liv, (int, float)):
      v["LivreBytes"] = int(liv)
    if isinstance(tam, (int, float)) and isinstance(liv, (int, float)) and tam > 0:
      v["LivrePct"] = round((liv / tam) * 100, 1)

  fisicos = _como_lista(dados.get("DiscosFisicos"))
  for d in fisicos:
    tam = d.get("TamanhoBytes")
    if isinstance(tam, (int, float)):
      d["TamanhoBytes"] = int(tam)
    if not d["MediaType"] and d["InterfaceType"] == "USB":
      d["MediaType"] = "Dispositivo USB"

  return {
      "volumes": volumes,
      "discos_fisicos": fisicos,
  }






# import json
# import subprocess


# def _eh_numero_valido(valor):
#   return isinstance(valor, (int, float)) and not isinstance(valor, bool)


# def _como_lista(valor):
#   if isinstance(valor, list):
#     return valor
#   if isinstance(valor, dict):
#     return [valor]
#   return []


# def _buscar_status_get_disk(modelo, mapa_storage):
#   chave = (modelo or "").strip().lower()
#   if not chave:
#     return None, None
#   if chave in mapa_storage:
#     return mapa_storage[chave]
#   for nome, status in mapa_storage.items():
#     if nome and (nome in chave or chave in nome):
#       return status
#   return None, None


# def obter_info_discos():
#   ps_script = """
# $volumes = Get-CimInstance Win32_LogicalDisk -ErrorAction SilentlyContinue |
#     Select-Object DeviceID, VolumeName, FileSystem, DriveType,
#         @{N='TamanhoBytes';E={if ($null -ne $_.Size) { [int64]$_.Size } else { 0 }}},
#         @{N='LivreBytes';E={if ($null -ne $_.FreeSpace) { [int64]$_.FreeSpace } else { 0 }}}

# $fisicos = Get-CimInstance Win32_DiskDrive -ErrorAction SilentlyContinue |
#     Select-Object DeviceID, Model, MediaType, InterfaceType,
#         @{N='TamanhoBytes';E={if ($null -ne $_.Size) { [int64]$_.Size } else { 0 }}}

# $storage = @()
# try {
#     $storage = Get-Disk -ErrorAction Stop |
#         Select-Object FriendlyName, OperationalStatus, HealthStatus
# } catch {
#     $storage = @()
# }

# [PSCustomObject]@{
#     Volumes = @($volumes)
#     Discos  = @($fisicos)
#     Storage = @($storage)
# } | ConvertTo-Json -Depth 3 -Compress
# """
#   proc = subprocess.run(
#       [
#           "powershell",
#           "-NoProfile",
#           "-ExecutionPolicy",
#           "Bypass",
#           "-Command",
#           ps_script,
#       ],
#       capture_output=True,
#       text=True,
#       check=True,
#   )
#   bruto = json.loads(proc.stdout)

#   mapa_storage = {}
#   for s in _como_lista(bruto.get("Storage")):
#     nome = (s.get("FriendlyName") or "").strip().lower()
#     if nome:
#       mapa_storage[nome] = (
#           s.get("HealthStatus"),
#           s.get("OperationalStatus"),
#       )

#   volumes = []
#   for v in _como_lista(bruto.get("Volumes")):
#     tam = v.get("TamanhoBytes")
#     livre = v.get("LivreBytes")
#     tam_int = int(tam) if _eh_numero_valido(tam) else 0
#     livre_int = int(livre) if _eh_numero_valido(livre) else 0
#     volumes.append({
#         "DeviceID": (v.get("DeviceID") or "").strip(),
#         "VolumeName": (v.get("VolumeName") or "").strip(),
#         "FileSystem": (v.get("FileSystem") or "").strip(),
#         "DriveType": v.get("DriveType"),
#         "TamanhoBytes": tam_int,
#         "LivreBytes": livre_int,
#         "ComCapacidade": tam_int > 0,
#     })

#   discos = []
#   for d in _como_lista(bruto.get("Discos")):
#     tam = d.get("TamanhoBytes")
#     tam_int = int(tam) if _eh_numero_valido(tam) else 0
#     modelo = (d.get("Model") or "").strip()
#     health, op_status = _buscar_status_get_disk(modelo, mapa_storage)

#     discos.append({
#         "DeviceID": (d.get("DeviceID") or "").strip(),
#         "Model": modelo,
#         "MediaType": d.get("MediaType"),
#         "InterfaceType": (d.get("InterfaceType") or "").strip(),
#         "TamanhoBytes": tam_int,
#         "ComCapacidade": tam_int > 0,
#         "HealthStatus": health,
#         "OperationalStatus": op_status,
#     })

#   return {
#       "Volumes": volumes,
#       "Discos": discos,
#   }






def coletar_dados_pc():
  return {
      "coletado_em": datetime.datetime.now().isoformat(),
      "sistema": obter_info_sistema(),
      "cpu": obter_info_cpu(),
      "memoria": obter_info_memoria(),
      "discos": obter_info_discos(),
  }
import ctypes
import os


def habilitar_ansi_windows():
  if os.name != "nt":
    return
  try:
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
    modo = ctypes.c_uint32()
    if kernel32.GetConsoleMode(handle, ctypes.byref(modo)):
      enable_virtual_terminal_processing = 0x0004
      kernel32.SetConsoleMode(
          handle, modo.value | enable_virtual_terminal_processing
      )
  except Exception:
    pass


def calcular_resumo(amostras):
  metricas = [
      "rx_mbps",
      "tx_mbps",
      "ping_ms",
      "jitter_ms",
      "perda_pct",
      "dns_ms",
  ]
  resumo = {"total_amostras": len(amostras)}

  for campo in metricas:
    valores = [
        a[campo]
        for a in amostras
        if a.get(campo) is not None and isinstance(a.get(campo), (int, float))
    ]
    if valores:
      resumo[campo] = {
          "media": round(sum(valores) / len(valores), 3),
          "maximo": round(max(valores), 3),
          "qtd_validas": len(valores),
      }
    else:
      resumo[campo] = {
          "media": None,
          "maximo": None,
          "qtd_validas": 0,
      }

  return resumo


def _fmt_par(dados_metrica, unidade=""):
  if not isinstance(dados_metrica, dict):
    return "-"
  med = dados_metrica.get("media")
  mx = dados_metrica.get("maximo")
  if med is None and mx is None:
    return "-"
  med_str = f"{med}" if med is not None else "-"
  mx_str = f"{mx}" if mx is not None else "-"
  suf = f" {unidade}" if unidade else ""
  return f"{med_str}/{mx_str}{suf}"


def imprimir_resumo_sessao(resumo, aviso_enlace=None):
  habilitar_ansi_windows()
  verde = "\033[92m"
  reset = "\033[0m"

  colunas = [
      "Amostras",
      "Ping med/max",
      "Jitter med/max",
      "Perda med/max",
      "RX med/max",
      "TX med/max",
      "DNS med/max",
  ]
  linha = [
      str(resumo.get("total_amostras", 0)),
      _fmt_par(resumo.get("ping_ms"), "ms"),
      _fmt_par(resumo.get("jitter_ms"), "ms"),
      _fmt_par(resumo.get("perda_pct"), "%"),
      _fmt_par(resumo.get("rx_mbps"), "Mbps"),
      _fmt_par(resumo.get("tx_mbps"), "Mbps"),
      _fmt_par(resumo.get("dns_ms"), "ms"),
  ]

  larguras = [max(len(colunas[i]), len(linha[i])) for i in range(len(colunas))]
  sep = "+-" + "-+-".join("-" * w for w in larguras) + "-+"
  fmt_linha = "| " + " | ".join(f"{{:<{w}}}" for w in larguras) + " |"

  tabela = "\n".join([
      "\nResumo da sessao (media / maximo):",
      sep,
      fmt_linha.format(*colunas),
      sep,
      fmt_linha.format(*linha),
      sep,
  ])
  print(f"{verde}{tabela}{reset}")

  if aviso_enlace:
    print(aviso_enlace)
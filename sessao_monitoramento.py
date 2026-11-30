import datetime
import json
import threading
import time
from info_pc import coletar_dados_pc
from metricas_rede import coletar_dados_fixos, medir_dns, medir_ping
from net_interface import comparar_velocidade_enlace, ler_bytes_interface
from relatorio_sessao import calcular_resumo, imprimir_resumo_sessao


class SessaoMonitoramento:

    def __init__(
        self,
        id_sessao,
        nome_interface,
        destino,
        host_dns=None,
        erro_dns=None,
    ):
        self.dados = coletar_dados_fixos(
            id_sessao=id_sessao,
            interface_alvo=nome_interface,
            destino=destino,
        )
        self.dados["dados_pc"] = coletar_dados_pc()
        self.dados["host_dns"] = host_dns
        self.dados["erro_dns"] = erro_dns
        self.nome_interface = nome_interface
        self.destino = destino
        self.host_dns = host_dns
        self.dados["amostras"] = []

        self._lock_marcacao = threading.Lock()
        self._marcacao_ativa = False

    def iniciar_marcacao(self):
        with self._lock_marcacao:
            self._marcacao_ativa = True

    def parar_marcacao(self):
        with self._lock_marcacao:
            self._marcacao_ativa = False

    def marcacao_esta_ativa(self):
        with self._lock_marcacao:
            return self._marcacao_ativa

    def coletar_amostra(self, rx_ant, tx_ant, t_ant, on_log=None):
        t_atual = time.perf_counter()
        dt = max(t_atual - t_ant, 0.001)

        marcada = self.marcacao_esta_ativa()
        rx_atual, tx_atual = ler_bytes_interface(self.nome_interface)

        if rx_ant is not None and rx_atual is not None and rx_atual >= rx_ant:
            delta_rx = rx_atual - rx_ant
            rx_mbps = round((delta_rx * 8) / (dt * 1_000_000), 3)
        else:
            delta_rx = None
            rx_mbps = None

        if tx_ant is not None and tx_atual is not None and tx_atual >= tx_ant:
            delta_tx = tx_atual - tx_ant
            tx_mbps = round((delta_tx * 8) / (dt * 1_000_000), 3)
        else:
            delta_tx = None
            tx_mbps = None

        ping_ms, jitter_ms, perda_pct = medir_ping(self.destino, count=3)
        dns_ms = medir_dns(self.host_dns) if self.host_dns else None

        amostra = {
            "timestamp": datetime.datetime.now().isoformat(),
            "marcada": marcada,
            "delta_rx_bytes": delta_rx,
            "delta_tx_bytes": delta_tx,
            "rx_mbps": rx_mbps,
            "tx_mbps": tx_mbps,
            "ping_ms": ping_ms,
            "jitter_ms": jitter_ms,
            "perda_pct": perda_pct,
            "dns_ms": dns_ms,
        }
        self.dados["amostras"].append(amostra)

        marcador = "[ANALISE] " if marcada else ""
        linha = (
            f"{marcador}{amostra['timestamp']} | RX: {rx_mbps} Mbps | TX:"
            f" {tx_mbps} Mbps | Ping: {ping_ms} ms | Jitter: {jitter_ms} ms |"
            f" DNS: {dns_ms} ms"
        )
        if on_log:
            on_log(linha, tag="analise" if marcada else None)
        else:
            print(linha)

        return rx_atual, tx_atual, t_atual

    def executar(
        self, intervalo=2.0, amostras=None, on_log=None, stop_event=None
    ):
        rx_ant, tx_ant = ler_bytes_interface(self.nome_interface)
        t_ant = time.perf_counter()
        contador = 0

        try:
            while amostras is None or contador < amostras:
                if stop_event is not None:
                    if stop_event.wait(timeout=intervalo):
                        break
                else:
                    time.sleep(intervalo)

                rx_ant, tx_ant, t_ant = self.coletar_amostra(
                    rx_ant, tx_ant, t_ant, on_log=on_log
                )
                contador += 1
        except KeyboardInterrupt:
            if on_log:
                on_log("Encerrado pelo usuario.", tag="aviso")
            else:
                print("\nEncerrado pelo usuario.")

        amostras_marcadas = [
            a for a in self.dados["amostras"] if a.get("marcada") is True
        ]

        self.dados["fim_iso"] = datetime.datetime.now().isoformat()
        self.dados["resumo"] = calcular_resumo(self.dados["amostras"])
        self.dados["resumo_analise"] = (
            calcular_resumo(amostras_marcadas) if amostras_marcadas else None
        )
        aviso_enlace = comparar_velocidade_enlace(self.nome_interface)
        self.dados["aviso_enlace"] = aviso_enlace

        caminho_json = f"sessao_{self.dados['id_sessao']}.json"
        with open(caminho_json, "w", encoding="utf-8") as f:
            json.dump(self.dados, f, ensure_ascii=False, indent=2)

        if not on_log:
            imprimir_resumo_sessao(
                self.dados["resumo"], aviso_enlace=aviso_enlace
            )

        return caminho_json
    



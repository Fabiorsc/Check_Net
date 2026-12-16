import datetime
import json
import os
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from form_dados_ui import FormDadosUI
from info_pc import coletar_dados_pc
from metricas_rede import resolver_e_validar_alvo
from net_interface import listar_interfaces_rede
from sessao_monitoramento import SessaoMonitoramento
from util import _formatar_encoding_nome
from form_sobre import abrir_sobre

class FormMain(tk.Tk):

    def __init__(self):
        super().__init__()
        self.withdraw()
        self.title("Monitor de Desempenho de Rede")
        self.iconbitmap(os.path.join(os.path.dirname(__file__), "resources", "CheckNet.ico"))
        self.geometry("920x600")
        self.minsize(780, 480)

        self._stop_event = threading.Event()
        self._thread_monitor = None
        self._monitor_atual = None
        self._marcacao_ativa = False
        self._ultimo_json_gerado = None

        self._criar_menu()
        self._criar_widgets()
        self._carregar_interfaces()

        self.deiconify()
    # def __init__(self):
    #     super().__init__()
    #     self.title("Monitor de Desempenho de Rede")
    #     self.iconbitmap(os.path.join(os.path.dirname(__file__), "resources", "CheckNet.ico"))
    #     self.geometry("920x600")
    #     self.minsize(780, 480)

    #     self._stop_event = threading.Event()
    #     self._thread_monitor = None
    #     self._monitor_atual = None
    #     self._marcacao_ativa = False
    #     self._ultimo_json_gerado = None

    #     self._criar_menu()
    #     self._criar_widgets()
    #     self._carregar_interfaces()

    def _criar_menu(self):
        barra_menu = tk.Menu(self)

        menu_resultados = tk.Menu(barra_menu, tearoff=0)
        menu_resultados.add_command(
            label="Ver resultados completos",
            command=self._abrir_resultados_completos,
        )
        barra_menu.add_cascade(label="Resultados", menu=menu_resultados)
        
        menu_ajuda = tk.Menu(barra_menu, tearoff=0)
        menu_ajuda.add_command(label="Sobre", command=lambda: abrir_sobre(self, "CheckNet", "Monitor de Desempenho de Rede", os.path.join(os.path.dirname(__file__), "resources", "CheckNet.ico")))
        barra_menu.add_cascade(label="Ajuda", menu=menu_ajuda)
        
        self.config(menu=barra_menu)

    def _criar_widgets(self):
        frame_superior = ttk.Frame(self, padding=(12, 12, 12, 6))
        frame_superior.pack(fill=tk.X)
        frame_superior.columnconfigure(1, weight=1)

        ttk.Label(frame_superior, text="Interface de Rede:").grid(
            row=0, column=0, sticky=tk.W, pady=4, padx=(0, 8)
        )
        self.cmb_interface = ttk.Combobox(frame_superior, state="readonly")
        self.cmb_interface.grid(
            row=0, column=1, sticky=tk.EW, pady=4, padx=(0, 16)
        )

        ttk.Label(frame_superior, text="Destino (IP):").grid(
            row=1, column=0, sticky=tk.W, pady=4, padx=(0, 8)
        )
        self.txt_destino = ttk.Entry(frame_superior)
        self.txt_destino.grid(row=1, column=1, sticky=tk.EW, pady=4, padx=(0, 16))

        ttk.Label(frame_superior, text="Host DNS (opcional):").grid(
            row=2, column=0, sticky=tk.W, pady=4, padx=(0, 8)
        )
        self.txt_dns = ttk.Entry(frame_superior)
        self.txt_dns.grid(row=2, column=1, sticky=tk.EW, pady=4, padx=(0, 16))

        ttk.Label(frame_superior, text="Intervalo (segundos):").grid(
            row=3, column=0, sticky=tk.W, pady=4, padx=(0, 8)
        )
        vcmd = (self.register(self._validar_tecla_numero), "%P")
        self.txt_intervalo = ttk.Entry(
            frame_superior, validate="key", validatecommand=vcmd, width=15
        )
        self.txt_intervalo.insert(0, "2")
        self.txt_intervalo.grid(row=3, column=1, sticky=tk.W, pady=4)

        frame_botoes_acao = ttk.Frame(frame_superior)
        frame_botoes_acao.grid(row=0, column=2, rowspan=4, sticky=tk.NS, pady=4)

        self.btn_iniciar = ttk.Button(
            frame_botoes_acao,
            text="Iniciar verificação",
            width=22,
            command=self._iniciar_verificacao,
        )
        self.btn_iniciar.pack(fill=tk.X, pady=(0, 8), ipady=6)

        self.btn_parar = ttk.Button(
            frame_botoes_acao,
            text="Parar verificação",
            width=22,
            state=tk.DISABLED,
            command=self._parar_verificacao,
        )
        self.btn_parar.pack(fill=tk.X, ipady=6)

        frame_marcacao = ttk.Frame(self, padding=(12, 4, 12, 8))
        frame_marcacao.pack(fill=tk.X)

        self.btn_marcacao = ttk.Button(
            frame_marcacao,
            text="Iniciar marcação da análise",
            command=self._alternar_marcacao,
        )
        self.btn_marcacao.pack(anchor=tk.W, ipady=3, ipadx=10)

        frame_log = ttk.Frame(self, padding=(12, 0, 12, 12))
        frame_log.pack(fill=tk.BOTH, expand=True)

        self.txt_andamento = tk.Text(
            frame_log,
            wrap=tk.WORD,
            state=tk.DISABLED,
            font=("Consolas", 10),
            bg="#1e1e1e",
            fg="#e0e0e0",
            insertbackground="#ffffff",
            padx=8,
            pady=8,
        )
        scrollbar = ttk.Scrollbar(
            frame_log, orient=tk.VERTICAL, command=self.txt_andamento.yview
        )
        self.txt_andamento.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.txt_andamento.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.txt_andamento.tag_configure(
            "destaque", foreground="#4fc3f7", font=("Consolas", 10, "bold")
        )
        self.txt_andamento.tag_configure("aviso", foreground="#ffb74d")
        self.txt_andamento.tag_configure(
            "erro", foreground="#ef5350", font=("Consolas", 10, "bold")
        )
        self.txt_andamento.tag_configure("sucesso", foreground="#81c784")
        self.txt_andamento.tag_configure(
            "analise", foreground="#4caf50", font=("Consolas", 10, "bold")
        )
        self.txt_andamento.tag_configure(
            "link",
            foreground="#64b5f6",
            underline=True,
            font=("Consolas", 10, "bold"),
        )

        self.txt_andamento.tag_bind(
            "link", "<Enter>", lambda e: self.txt_andamento.config(cursor="hand2")
        )
        self.txt_andamento.tag_bind(
            "link", "<Leave>", lambda e: self.txt_andamento.config(cursor="")
        )
        self.txt_andamento.tag_bind(
            "link", "<Button-1>", lambda e: self._abrir_resultados_completos()
        )

    def _validar_tecla_numero(self, novo_valor):
        if novo_valor == "":
            return True
        return novo_valor.isdigit()

    def _obter_intervalo_valido(self):
        texto = self.txt_intervalo.get().strip()
        if not texto or not texto.isdigit():
            messagebox.showwarning(
                "Intervalo inválido",
                "Informe um número inteiro entre 1 e 86400 segundos.",
            )
            return None

        valor = int(texto)
        if valor < 1 or valor > 86400:
            messagebox.showwarning(
                "Intervalo fora do limite",
                "O intervalo deve ser no mínimo 1 e no máximo 86400 segundos.",
            )
            return None
        return valor

    def _carregar_interfaces(self):
        try:
            interfaces = listar_interfaces_rede()
        except Exception as exc:
            self._escrever_log(f"Erro ao listar interfaces: {exc}", tag="erro")
            interfaces = []

        nomes = []
        for item in interfaces:
            if isinstance(item, dict):
                interface_name = item.get("Name") or item.get("nome") or str(item)
                interface_name = _formatar_encoding_nome(interface_name)
                if "bluetooth" not in interface_name.lower():
                    nomes.append(interface_name)
            else:
                interface_name = str(item)
                if "bluetooth" not in interface_name.lower():
                    nomes.append(interface_name)

        self.cmb_interface["values"] = nomes
        if nomes:
            self.cmb_interface.current(0)

    def _escrever_log(self, texto, tag=None, quebra_linha=True):
        def _append():
            self.txt_andamento.configure(state=tk.NORMAL)
            sufixo = "\n" if quebra_linha else ""
            if tag:
                self.txt_andamento.insert(tk.END, texto + sufixo, tag)
            else:
                self.txt_andamento.insert(tk.END, texto + sufixo)
            self.txt_andamento.see(tk.END)
            self.txt_andamento.configure(state=tk.DISABLED)

        self.after(0, _append)

    def _limpar_log(self):
        self.txt_andamento.configure(state=tk.NORMAL)
        self.txt_andamento.delete("1.0", tk.END)
        self.txt_andamento.configure(state=tk.DISABLED)

    def _definir_estado_marcacao(self, ativa):
        self._marcacao_ativa = ativa
        if ativa:
            self.btn_marcacao.config(text="Parar marcação da análise")
            if self._monitor_atual is not None:
                self._monitor_atual.iniciar_marcacao()
        else:
            self.btn_marcacao.config(text="Iniciar marcação da análise")
            if self._monitor_atual is not None:
                self._monitor_atual.parar_marcacao()

    def _alternar_marcacao(self):
        self._definir_estado_marcacao(not self._marcacao_ativa)

    def _iniciar_verificacao(self):
        interface = self.cmb_interface.get().strip()
        if not interface:
            messagebox.showwarning("Atenção", "Selecione uma interface de rede.")
            return

        intervalo = self._obter_intervalo_valido()
        if intervalo is None:
            return

        ip_informado = self.txt_destino.get().strip() or None
        dns_informado = self.txt_dns.get().strip() or None

        self._limpar_log()
        self._ultimo_json_gerado = None

        id_sessao = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        self._escrever_log(f"ID da Sessão: {id_sessao}", tag="destaque")

        validacao = resolver_e_validar_alvo(
            ip_informado=ip_informado,
            dns_informado=dns_informado,
        )

        if validacao["erro_ip"] is not None:
            self._escrever_log(f"Erro: {validacao['erro_ip']}", tag="erro")
            dados_aborto = {
                "id_sessao": id_sessao,
                "erro_ip": validacao["erro_ip"],
                "dados_pc": coletar_dados_pc(),
            }
            caminho_erro = f"sessao_{id_sessao}_erro.json"
            with open(caminho_erro, "w", encoding="utf-8") as f:
                json.dump(dados_aborto, f, ensure_ascii=False, indent=2)
            self._ultimo_json_gerado = os.path.abspath(caminho_erro)
            self._escrever_log(f"Snapshot salvo em: {self._ultimo_json_gerado}")
            return

        if validacao["dns"] is None and validacao["erro_dns"] is not None:
            self._escrever_log(f"Aviso: {validacao['erro_dns']}", tag="aviso")

        self._alternar_estado_controles(executando=True)
        self._stop_event.clear()

        self._thread_monitor = threading.Thread(
            target=self._executar_sessao_background,
            args=(
                id_sessao,
                interface,
                validacao["ip"],
                validacao["dns"],
                validacao["erro_dns"],
                intervalo,
            ),
            daemon=True,
        )
        self._thread_monitor.start()

    def _executar_sessao_background(
        self, id_sessao, interface, ip, dns, erro_dns, intervalo
    ):
        monitor = SessaoMonitoramento(
            id_sessao=id_sessao,
            nome_interface=interface,
            destino=ip,
            host_dns=dns,
            erro_dns=erro_dns,
        )
        self._monitor_atual = monitor
        if self._marcacao_ativa:
            monitor.iniciar_marcacao()

        try:
            caminho_json = monitor.executar(
                intervalo=intervalo,
                amostras=None,
                on_log=self._escrever_log,
                stop_event=self._stop_event,
            )
            self._ultimo_json_gerado = os.path.abspath(caminho_json)
            self._escrever_log(
                "\nVerificação encerrada. Arquivo salvo em:"
                f" {self._ultimo_json_gerado}",
                tag="sucesso",
            )
            self._escrever_log("Clique aqui para ", quebra_linha=False)
            self._escrever_log("ver resultados completos", tag="link")
        except Exception as exc:
            self._escrever_log(f"Falha durante o monitoramento: {exc}", tag="erro")
        finally:
            self._monitor_atual = None
            self.after(0, self._finalizar_interface_sessao)

    def _finalizar_interface_sessao(self):
        self._definir_estado_marcacao(False)
        self._alternar_estado_controles(executando=False)

    def _parar_verificacao(self):
        if self._thread_monitor and self._thread_monitor.is_alive():
            self._escrever_log("Solicitando parada da verificação...", tag="aviso")
            self.btn_parar.config(state=tk.DISABLED)
            self._stop_event.set()

    def _alternar_estado_controles(self, executando):
        estado_inputs = tk.DISABLED if executando else tk.NORMAL
        estado_combo = tk.DISABLED if executando else "readonly"

        self.cmb_interface.config(state=estado_combo)
        self.txt_destino.config(state=estado_inputs)
        self.txt_dns.config(state=estado_inputs)
        self.txt_intervalo.config(state=estado_inputs)

        self.btn_iniciar.config(state=tk.DISABLED if executando else tk.NORMAL)
        self.btn_parar.config(state=tk.NORMAL if executando else tk.DISABLED)

    def _abrir_resultados_completos(self):
        if hasattr(self, "_form_resultados") and self._form_resultados.winfo_exists():
            self._form_resultados.lift()
            self._form_resultados.focus_force()
            if self._ultimo_json_gerado:
                self._form_resultados.events.carregar_json(self._ultimo_json_gerado)
            return

        self._form_resultados = FormDadosUI(
            self, caminho_json=self._ultimo_json_gerado
        )
import os
import tkinter as tk
from tkinter import ttk

from form_dados_handler import FormDadosEvents


class FormDadosUI(tk.Toplevel):

    def __init__(self, master=None, caminho_json=None):
        super().__init__(master)
        self.title("Resultados Completos da Sessão")
        self.iconbitmap(os.path.join(os.path.dirname(__file__), "resources", "CheckNet.ico"))
        self.geometry("1020x680")
        self.minsize(840, 520)

        self.events = FormDadosEvents(self)

        self._criar_barra_superior()
        self._criar_cabecalho_sessao()
        self._criar_abas()
        self._ligar_eventos()

        if caminho_json:
            self.events.carregar_json(caminho_json)

    def _criar_barra_superior(self):
        frame_topo = ttk.Frame(self, padding=(12, 10, 12, 6))
        frame_topo.pack(fill=tk.X)
        frame_topo.columnconfigure(1, weight=1)

        ttk.Label(frame_topo, text="Arquivo JSON:").grid(
            row=0, column=0, sticky=tk.W, padx=(0, 8)
        )
        self.lbl_arquivo = ttk.Label(
            frame_topo, text="Nenhum arquivo carregado", anchor=tk.W
        )
        self.lbl_arquivo.grid(row=0, column=1, sticky=tk.EW, padx=(0, 12))

        self.btn_abrir_json = ttk.Button(frame_topo, text="Abrir outro JSON...")
        self.btn_abrir_json.grid(row=0, column=2, padx=(0, 6))

        self.btn_fechar = ttk.Button(frame_topo, text="Fechar")
        self.btn_fechar.grid(row=0, column=3)

    # def _criar_cabecalho_sessao(self):
    #     frame_sessao = ttk.LabelFrame(
    #         self, text="Identificação e Contexto da Sessão", padding=(12, 8)
    #     )
    #     frame_sessao.pack(fill=tk.X, padx=12, pady=(0, 8))

    #     for col in (1, 3):
    #         frame_sessao.columnconfigure(col, weight=1)

    #     self.lbl_id_sessao = ttk.Label(frame_sessao, text="-")
    #     self.lbl_periodo = ttk.Label(frame_sessao, text="-")
    #     self.lbl_interface = ttk.Label(frame_sessao, text="-")
    #     self.lbl_alvo = ttk.Label(frame_sessao, text="-")
    #     self.lbl_aviso_enlace = ttk.Label(frame_sessao, text="-")
    #     self.lbl_erro_dns = ttk.Label(frame_sessao, text="-")

    #     ttk.Label(frame_sessao, text="ID da Sessão:").grid(
    #         row=0, column=0, sticky=tk.W, padx=(0, 6), pady=2
    #     )
    #     self.lbl_id_sessao.grid(row=0, column=1, sticky=tk.W, padx=(0, 16), pady=2)

    #     ttk.Label(frame_sessao, text="Início / Fim:").grid(
    #         row=0, column=2, sticky=tk.W, padx=(0, 6), pady=2
    #     )
    #     self.lbl_periodo.grid(row=0, column=3, sticky=tk.W, pady=2)

    #     ttk.Label(frame_sessao, text="Interface:").grid(
    #         row=1, column=0, sticky=tk.W, padx=(0, 6), pady=2
    #     )
    #     self.lbl_interface.grid(row=1, column=1, sticky=tk.W, padx=(0, 16), pady=2)

    #     ttk.Label(frame_sessao, text="Alvo (IP / DNS):").grid(
    #         row=1, column=2, sticky=tk.W, padx=(0, 6), pady=2
    #     )
    #     self.lbl_alvo.grid(row=1, column=3, sticky=tk.W, pady=2)

    #     ttk.Label(frame_sessao, text="Aviso Enlace:").grid(
    #         row=2, column=0, sticky=tk.W, padx=(0, 6), pady=2
    #     )
    #     self.lbl_aviso_enlace.grid(
    #         row=2, column=1, sticky=tk.W, padx=(0, 16), pady=2
    #     )

    #     ttk.Label(frame_sessao, text="Status / Erro DNS:").grid(
    #         row=2, column=2, sticky=tk.W, padx=(0, 6), pady=2
    #     )
    #     self.lbl_erro_dns.grid(row=2, column=3, sticky=tk.W, pady=2)

    def _criar_cabecalho_sessao(self):
            frame_sessao = ttk.LabelFrame(
                self, text="Identificação e Contexto da Sessão", padding=(12, 8)
            )
            frame_sessao.pack(fill=tk.X, padx=12, pady=(0, 8))

            frame_sessao.columnconfigure(1, weight=1)
            frame_sessao.columnconfigure(3, weight=1)
            frame_sessao.columnconfigure(4, weight=0)
            frame_sessao.columnconfigure(5, weight=0, minsize=95)

            self.lbl_id_sessao = ttk.Label(frame_sessao, text="-")
            self.lbl_periodo = ttk.Label(frame_sessao, text="-")
            self.lbl_interface = ttk.Label(frame_sessao, text="-")
            self.lbl_alvo = ttk.Label(frame_sessao, text="-")
            self.lbl_status = tk.Label(
                frame_sessao, text="-", font=("Segoe UI", 9, "bold")
            )

            ttk.Label(frame_sessao, text="ID da Sessão:").grid(
                row=0, column=0, sticky=tk.W, padx=(0, 6), pady=2
            )
            self.lbl_id_sessao.grid(row=0, column=1, sticky=tk.W, padx=(0, 16), pady=2)

            ttk.Label(frame_sessao, text="Início / Fim:").grid(
                row=0, column=2, sticky=tk.W, padx=(0, 6), pady=2
            )
            self.lbl_periodo.grid(
                row=0, column=3, sticky=tk.W, padx=(0, 16), pady=2
            )

            ttk.Label(frame_sessao, text="Status:").grid(
                row=0, column=4, sticky=tk.E, padx=(6, 6), pady=2
            )
            self.lbl_status.grid(row=0, column=5, sticky=tk.W, pady=2)

            ttk.Label(frame_sessao, text="Interface:").grid(
                row=1, column=0, sticky=tk.W, padx=(0, 6), pady=2
            )
            self.lbl_interface.grid(row=1, column=1, sticky=tk.W, padx=(0, 16), pady=2)

            ttk.Label(frame_sessao, text="Alvo (IP / DNS):").grid(
                row=1, column=2, sticky=tk.W, padx=(0, 6), pady=2
            )
            self.lbl_alvo.grid(
                row=1, column=3, sticky=tk.W, padx=(0, 16), pady=2
            )

            frame_ocorrencias = ttk.LabelFrame(
                self, text="Avisos e Ocorrências", padding=(12, 6)
            )
            frame_ocorrencias.pack(fill=tk.X, padx=12, pady=(0, 8))
            frame_ocorrencias.columnconfigure(0, weight=1)

            colunas_oc = ("indicador", "mensagem")
            self.tree_ocorrencias = ttk.Treeview(
                frame_ocorrencias,
                columns=colunas_oc,
                show="headings",
                height=3,
                selectmode="browse",
            )
            self.tree_ocorrencias.heading("indicador", text="Indicador")
            self.tree_ocorrencias.heading("mensagem", text="Mensagem")
            self.tree_ocorrencias.column("indicador", width=180, stretch=False, anchor=tk.W)
            self.tree_ocorrencias.column("mensagem", width=680, stretch=True, anchor=tk.W)

            self.tree_ocorrencias.tag_configure(
                "erro_critico", foreground="#b71c1c", background="#fdecea"
            )
            self.tree_ocorrencias.tag_configure(
                "aviso", foreground="#f7a918", background="#ffffff"
            )
            self.tree_ocorrencias.tag_configure(
                "normal", foreground="#333333", background="#ffffff"
            )

            scroll_oc = ttk.Scrollbar(
                frame_ocorrencias,
                orient=tk.VERTICAL,
                command=self.tree_ocorrencias.yview,
            )
            self.tree_ocorrencias.configure(yscrollcommand=scroll_oc.set)

            self.tree_ocorrencias.grid(row=0, column=0, sticky=tk.EW)
            scroll_oc.grid(row=0, column=1, sticky=tk.NS)

    def _criar_abas(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        self._criar_aba_resumos()
        self._criar_aba_amostras()
        self._criar_aba_dados_pc()
        self._criar_aba_json_bruto()

    def _criar_aba_resumos(self):
        aba = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(aba, text="Resumos")
        aba.rowconfigure(0, weight=1)
        aba.columnconfigure(0, weight=1)

        colunas = ("metrica", "todas_amostras", "amostras_marcadas")
        self.tree_resumo = ttk.Treeview(
            aba,
            columns=colunas,
            show="headings",
            selectmode="browse",
        )
        self.tree_resumo.heading("metrica", text="Métrica")
        self.tree_resumo.heading("todas_amostras", text="Todas as amostras")
        self.tree_resumo.heading("amostras_marcadas", text="Amostras marcadas")

        self.tree_resumo.column("metrica", width=280, anchor=tk.W)
        self.tree_resumo.column("todas_amostras", width=260, anchor=tk.W)
        self.tree_resumo.column("amostras_marcadas", width=260, anchor=tk.W)

        scroll_y = ttk.Scrollbar(
            aba, orient=tk.VERTICAL, command=self.tree_resumo.yview
        )
        self.tree_resumo.configure(yscrollcommand=scroll_y.set)

        self.tree_resumo.grid(row=0, column=0, sticky=tk.NSEW)
        scroll_y.grid(row=0, column=1, sticky=tk.NS)

    def _criar_aba_amostras(self):
        aba = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(aba, text="Amostras")
        aba.rowconfigure(1, weight=1)
        aba.columnconfigure(0, weight=1)

        barra_filtro = ttk.Frame(aba)
        barra_filtro.grid(row=0, column=0, sticky=tk.EW, pady=(0, 8))

        self.var_apenas_marcadas = tk.BooleanVar(value=False)
        self.chk_apenas_marcadas = ttk.Checkbutton(
            barra_filtro,
            text="Exibir apenas amostras marcadas",
            variable=self.var_apenas_marcadas,
        )
        self.chk_apenas_marcadas.pack(side=tk.LEFT)

        self.lbl_contagem_amostras = ttk.Label(barra_filtro, text="")
        self.lbl_contagem_amostras.pack(side=tk.RIGHT)

        colunas = (
            "timestamp",
            "marcada",
            "rx_mbps",
            "tx_mbps",
            "ping_ms",
            "jitter_ms",
            "perda_pct",
            "dns_ms",
        )
        self.tree_amostras = ttk.Treeview(
            aba, columns=colunas, show="headings", selectmode="browse"
        )

        cabecalhos = {
            "timestamp": "Timestamp",
            "marcada": "Marcada",
            "rx_mbps": "RX (Mbps)",
            "tx_mbps": "TX (Mbps)",
            "ping_ms": "Ping (ms)",
            "jitter_ms": "Jitter (ms)",
            "perda_pct": "Perda (%)",
            "dns_ms": "DNS (ms)",
        }
        larguras = {
            "timestamp": 190,
            "marcada": 80,
            "rx_mbps": 95,
            "tx_mbps": 95,
            "ping_ms": 90,
            "jitter_ms": 90,
            "perda_pct": 90,
            "dns_ms": 90,
        }

        for col in colunas:
            self.tree_amostras.heading(col, text=cabecalhos[col])
            ancora = tk.W if col == "timestamp" else tk.CENTER
            self.tree_amostras.column(col, width=larguras[col], anchor=ancora)

        self.tree_amostras.tag_configure("marcada", background="#e8f5e9")

        scroll_y = ttk.Scrollbar(
            aba, orient=tk.VERTICAL, command=self.tree_amostras.yview
        )
        self.tree_amostras.configure(yscrollcommand=scroll_y.set)

        self.tree_amostras.grid(row=1, column=0, sticky=tk.NSEW)
        scroll_y.grid(row=1, column=1, sticky=tk.NS)

    def _criar_aba_dados_pc(self):
        aba = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(aba, text="Dados do PC")
        aba.rowconfigure(0, weight=1)
        aba.columnconfigure(0, weight=1)

        self.tree_dados_pc = ttk.Treeview(
            aba, columns=("valor",), show="tree headings"
        )
        self.tree_dados_pc.heading("#0", text="Propriedade")
        self.tree_dados_pc.heading("valor", text="Valor")
        self.tree_dados_pc.column("#0", width=360, anchor=tk.W)
        self.tree_dados_pc.column("valor", width=540, anchor=tk.W)

        scroll_y = ttk.Scrollbar(
            aba, orient=tk.VERTICAL, command=self.tree_dados_pc.yview
        )
        self.tree_dados_pc.configure(yscrollcommand=scroll_y.set)

        self.tree_dados_pc.grid(row=0, column=0, sticky=tk.NSEW)
        scroll_y.grid(row=0, column=1, sticky=tk.NS)

    def _criar_aba_json_bruto(self):
        aba = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(aba, text="JSON Bruto")
        aba.rowconfigure(0, weight=1)
        aba.columnconfigure(0, weight=1)

        self.txt_json_bruto = tk.Text(
            aba, wrap=tk.NONE, state=tk.DISABLED, font=("Consolas", 10)
        )
        scroll_y = ttk.Scrollbar(
            aba, orient=tk.VERTICAL, command=self.txt_json_bruto.yview
        )
        scroll_x = ttk.Scrollbar(
            aba, orient=tk.HORIZONTAL, command=self.txt_json_bruto.xview
        )
        self.txt_json_bruto.configure(
            yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set
        )

        self.txt_json_bruto.grid(row=0, column=0, sticky=tk.NSEW)
        scroll_y.grid(row=0, column=1, sticky=tk.NS)
        scroll_x.grid(row=1, column=0, sticky=tk.EW)

    def _ligar_eventos(self):
        self.btn_abrir_json.config(command=self.events.on_abrir_json)
        self.btn_fechar.config(command=self.events.on_fechar)
        self.chk_apenas_marcadas.config(command=self.events.on_filtrar_amostras)


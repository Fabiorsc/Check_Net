import json
import os
import tkinter as tk
from tkinter import filedialog, messagebox
import unicodedata
from util import _formatar_data_hora, _format_value, _formatar_tamanho_bytes, _get_label_resumo, _get_label_pc

class FormDadosEvents:

    def __init__(self, ui):
        self.ui = ui
        self.dados_json = None

    def on_abrir_json(self):
        caminho = filedialog.askopenfilename(
            parent=self.ui,
            title="Selecionar arquivo JSON da sessão",
            filetypes=[("Arquivos JSON", "*.json"), ("Todos os arquivos", "*.*")],
        )
        if caminho:
            self.carregar_json(caminho)

    def on_fechar(self):
        self.ui.destroy()

    def on_filtrar_amostras(self):
        if not isinstance(self.dados_json, dict):
            return
        amostras = self.dados_json.get("amostras") or []
        apenas_marcadas = self.ui.var_apenas_marcadas.get()
        self._preencher_amostras(amostras, apenas_marcadas=apenas_marcadas)

    def carregar_json(self, caminho_json):
        if not caminho_json or not os.path.exists(caminho_json):
            messagebox.showwarning(
                "Arquivo não encontrado",
                f"Não foi possível localizar o arquivo:\n{caminho_json}",
                parent=self.ui,
            )
            return

        try:
            with open(caminho_json, "r", encoding="utf-8") as f:
                conteudo_bruto = f.read()
            dados = json.loads(conteudo_bruto)
        except Exception as exc:
            messagebox.showerror(
                "Erro ao ler JSON",
                f"Falha ao carregar o arquivo JSON:\n{exc}",
                parent=self.ui,
            )
            return

        self.dados_json = dados if isinstance(dados, dict) else {}
        self.ui.lbl_arquivo.config(text=os.path.abspath(caminho_json))

        self._preencher_cabecalho(self.dados_json)
        self._preencher_resumos(self.dados_json)

        amostras = self.dados_json.get("amostras") or []
        self._preencher_amostras(
            amostras, apenas_marcadas=self.ui.var_apenas_marcadas.get()
        )

        dados_pc = self.dados_json.get("dados_pc")
        self._preencher_dados_pc(dados_pc)

        self._preencher_json_bruto(conteudo_bruto)

    def _normalizar_chave(self, chave):
        texto = str(chave).strip().lower()
        sem_acento = "".join(
            ch
            for ch in unicodedata.normalize("NFD", texto)
            if unicodedata.category(ch) != "Mn"
        )
        return sem_acento.replace(" ", "_").replace("-", "_")

    def _buscar_campo(self, dicionario, candidatos):
        if not isinstance(dicionario, dict):
            return None

        alvos_norm = [self._normalizar_chave(c) for c in candidatos]

        mapa_atual = {
            self._normalizar_chave(k): v for k, v in dicionario.items()
        }
        for alvo in alvos_norm:
            if alvo in mapa_atual and mapa_atual[alvo] not in (None, ""):
                return mapa_atual[alvo]

        for valor in dicionario.values():
            if isinstance(valor, dict):
                encontrado = self._buscar_campo(valor, candidatos)
                if encontrado not in (None, ""):
                    return encontrado

        return None

    def _extrair_ocorrencias(self, dados):
        ocorrencias = []
        if not isinstance(dados, dict):
            return ocorrencias

        chaves_conhecidas = [
            ("aviso_enlace", "aviso enlace"),
            ("erro_dns", "erro dns"),
            ("erro_ip", "erro ip"),
        ]
        ja_adicionadas = set()

        for chave_bruta, rotulo in chaves_conhecidas:
            valor = self._buscar_campo(dados, [chave_bruta])
            if valor not in (None, "", False):
                ocorrencias.append((rotulo, str(valor)))
                ja_adicionadas.add(self._normalizar_chave(chave_bruta))

        for chave, valor in dados.items():
            chave_norm = self._normalizar_chave(chave)
            if chave_norm in ja_adicionadas:
                continue
            if chave_norm.startswith("erro_") or chave_norm.startswith("aviso_"):
                if valor not in (None, "", False):
                    rotulo = chave_norm.replace("_", " ")
                    ocorrencias.append((rotulo, str(valor)))
                    ja_adicionadas.add(chave_norm)

        extras = dados.get("ocorrencias")
        if isinstance(extras, list):
            for item in extras:
                if isinstance(item, dict):
                    rotulo = str(item.get("tipo") or item.get("chave") or "ocorrencia")
                    msg = item.get("mensagem") or item.get("valor") or ""
                    if str(msg).strip():
                        ocorrencias.append((rotulo.lower(), str(msg)))
                elif item not in (None, ""):
                    ocorrencias.append(("ocorrencia", str(item)))
        elif isinstance(extras, dict):
            for chave, valor in extras.items():
                if valor not in (None, "", False):
                    ocorrencias.append(
                        (self._normalizar_chave(chave).replace("_", " "), str(valor))
                    )

        return ocorrencias

    def _tem_falha(self, ocorrencias):
            for rotulo, _ in ocorrencias:
                r = rotulo.lower()
                if "erro" in r or "falha" in r or "critico" in r or "crítico" in r:
                    return True
            return False

    def _preencher_cabecalho(self, dados):
        id_sessao = self._buscar_campo(
            dados, ["id_sessao", "sessao_id", "id"]
        ) or "-"

        inicio_bruto = self._buscar_campo(
            dados, ["inicio_iso", "timestamp_inicio", "inicio", "data_inicio"]
        )
        fim_bruto = self._buscar_campo(
            dados, ["fim_iso", "timestamp_fim", "fim", "data_fim"]
        )

        inicio = (
            _formatar_data_hora(inicio_bruto)
            if inicio_bruto not in (None, "")
            else "-"
        )
        fim = (
            _formatar_data_hora(fim_bruto)
            if fim_bruto not in (None, "")
            else "-"
        )
        periodo = (
            f"{inicio}  ->  {fim}"
            if (inicio != "-" or fim != "-")
            else "Sessão interrompida / sem data"
        )

        interface = (
            self._buscar_campo(
                dados,
                [
                    "interface_alvo",
                    "nome_interface",
                    "interface",
                    "rede_interface",
                    "adaptador",
                    "name",
                ],
            )
            or "-"
        )

        destino = (
            self._buscar_campo(
                dados,
                [
                    "destino_alvo",
                    "destino",
                    "ip",
                    "ip_destino",
                    "ip_alvo",
                    "alvo_ip",
                    "host_ip",
                ],
            )
            or "-"
        )

        host_dns = (
            self._buscar_campo(
                dados,
                [
                    "host_dns",
                    "dns_alvo",
                    "dns",
                    "alvo_dns",
                    "servidor_dns",
                    "dns_host",
                    "nome_dns",
                ],
            )
            or "-"
        )

        alvo = f"{destino} / {host_dns}"

        ocorrencias = self._extrair_ocorrencias(dados)
        falha = self._tem_falha(ocorrencias)
        status_texto = "Falha" if falha else "Sucesso"
        cor_status = "#b71c1c" if falha else "#1b5e20"

        self.ui.lbl_id_sessao.config(text=str(id_sessao))
        self.ui.lbl_periodo.config(text=str(periodo))
        self.ui.lbl_interface.config(text=str(interface))
        self.ui.lbl_alvo.config(text=str(alvo))
        self.ui.lbl_status.config(text=status_texto, fg=cor_status)

        if hasattr(self.ui, "tree_ocorrencias"):
            tree = self.ui.tree_ocorrencias
            for item in tree.get_children():
                tree.delete(item)

            if ocorrencias:
                for rotulo, msg in ocorrencias:
                    indicador = f"{str(rotulo).strip().upper()}:"
                    tag = self._classificar_ocorrencia(rotulo)
                    tree.insert("", tk.END, values=(indicador, str(msg)), tags=(tag,))
            else:
                tree.insert(
                    "",
                    tk.END,
                    values=("STATUS:", "Nenhuma ocorrência registrada."),
                    tags=("normal",),
                )

    def _preencher_amostras(self, amostras, apenas_marcadas=False):
        tree = self.ui.tree_amostras
        for item in tree.get_children():
            tree.delete(item)

        lista_filtrada = [
            a for a in amostras if (not apenas_marcadas or a.get("marcada") is True)
        ]

        for amostra in lista_filtrada:
            marcada_bool = amostra.get("marcada") is True
            valores = (
                _formatar_data_hora(amostra.get("timestamp")),
                "Sim" if marcada_bool else "Não",
                self._fmt_num(amostra.get("rx_mbps")),
                self._fmt_num(amostra.get("tx_mbps")),
                self._fmt_num(amostra.get("ping_ms")),
                self._fmt_num(amostra.get("jitter_ms")),
                self._fmt_num(amostra.get("perda_pct")),
                self._fmt_num(amostra.get("dns_ms")),
            )
            tags = ("marcada",) if marcada_bool else ()
            tree.insert("", tk.END, values=valores, tags=tags)

        total_marcadas = sum(1 for a in amostras if a.get("marcada") is True)
        self.ui.lbl_contagem_amostras.config(
            text=(
                f"Exibindo {len(lista_filtrada)} de {len(amostras)} amostras"
                f" ({total_marcadas} marcadas)"
            )
        )
    def _classificar_ocorrencia(self, rotulo):
            r = str(rotulo).lower()
            if "erro" in r or "falha" in r or "critico" in r or "crítico" in r:
                return "erro_critico"
            return "aviso"

    def _preencher_resumos(self, dados):
        tree = self.ui.tree_resumo
        for item in tree.get_children():
            tree.delete(item)

        resumo_geral = dados.get("resumo")
        resumo_analise = dados.get("resumo_analise")

        linhas_geral = self._achatar_resumo(resumo_geral)
        linhas_analise = self._achatar_resumo(resumo_analise)

        if not linhas_geral and not linhas_analise:
            tree.insert(
                "",
                tk.END,
                values=(
                    "Resumo não disponível",
                    "-",
                    "Nenhuma amostra marcada para análise",
                ),
            )
            return

        ordem_metricas = []
        for chave, _ in linhas_geral:
            if chave not in ordem_metricas:
                ordem_metricas.append(chave)
        for chave, _ in linhas_analise:
            if chave not in ordem_metricas:
                ordem_metricas.append(chave)

        mapa_geral = dict(linhas_geral)
        mapa_analise = dict(linhas_analise)

        for metrica in ordem_metricas:
            val_geral = mapa_geral.get(metrica, "-")
            val_analise = mapa_analise.get(
                metrica,
                "-" if resumo_analise else "Sem amostras marcadas",
            )
            texto_metrica = _get_label_resumo(metrica)
            tree.insert("", tk.END, values=(texto_metrica, val_geral, val_analise))

    # def _achatar_resumo(self, resumo, prefixo=""):
    #     if not resumo:
    #         return []
    #     if not isinstance(resumo, dict):
    #         rotulo = prefixo or "Valor"
    #         return [(rotulo, self._fmt_num(resumo))]

    #     itens = []
    #     for chave, valor in resumo.items():
    #         rotulo = f"{prefixo}.{chave}" if prefixo else str(chave)
    #         if isinstance(valor, dict):
    #             itens.extend(self._achatar_resumo(valor, prefixo=rotulo))
    #         elif isinstance(valor, list):
    #             texto_lista = (
    #                 ", ".join(self._fmt_num(x) for x in valor) if valor else "-"
    #             )
    #             itens.append((rotulo, texto_lista))
    #         else:
    #             itens.append((rotulo, self._fmt_num(valor)))
    #     return itens

    # def _preencher_amostras(self, amostras, apenas_marcadas=False):
    #     tree = self.ui.tree_amostras
    #     for item in tree.get_children():
    #         tree.delete(item)

    #     lista_filtrada = [
    #         a for a in amostras if (not apenas_marcadas or a.get("marcada") is True)
    #     ]

    #     for amostra in lista_filtrada:
    #         marcada_bool = amostra.get("marcada") is True
    #         valores = (
    #             amostra.get("timestamp", "-"),
    #             "Sim" if marcada_bool else "Não",
    #             self._fmt_num(amostra.get("rx_mbps")),
    #             self._fmt_num(amostra.get("tx_mbps")),
    #             self._fmt_num(amostra.get("ping_ms")),
    #             self._fmt_num(amostra.get("jitter_ms")),
    #             self._fmt_num(amostra.get("perda_pct")),
    #             self._fmt_num(amostra.get("dns_ms")),
    #         )
    #         tags = ("marcada",) if marcada_bool else ()
    #         tree.insert("", tk.END, values=valores, tags=tags)

    #     total_marcadas = sum(1 for a in amostras if a.get("marcada") is True)
    #     self.ui.lbl_contagem_amostras.config(
    #         text=(
    #             f"Exibindo {len(lista_filtrada)} de {len(amostras)} amostras"
    #             f" ({total_marcadas} marcadas)"
    #         )
    #     )

    def _preencher_dados_pc(self, dados_pc):
        tree = self.ui.tree_dados_pc
        for item in tree.get_children():
            tree.delete(item)

        if not dados_pc:
            tree.insert("", tk.END, text="dados_pc", values=("Não disponível",))
            return

        self._inserir_no_tree_pc(tree, "", dados_pc, caminho=[])

    def _rotulo_item_lista_especial(self, caminho_norm, item, indice):
        if caminho_norm == ["cpu", "processadores"]:
            if isinstance(item, dict):
                nome = self._buscar_campo(
                    item, ["name", "nome", "processor", "descricao"]
                )
                return str(nome) if nome is not None else f"Processador {indice}"
            return str(item)

        if caminho_norm == ["memoria", "pentes"]:
            if isinstance(item, dict):
                locator = self._buscar_campo(item, ["banklabel", "bank_label", "bank"])
                if not locator:
                    locator = self._buscar_campo(item, ["devicelocator", "device_locator", "locator", "slot", "banco"])
                return str(locator) if locator is not None else f"Pente {indice}"
            return str(item)

        if caminho_norm == ["discos", "volumes"]:
            if isinstance(item, dict):
                dev_id = self._buscar_campo(
                    item, ["deviceid", "device_id", "volume", "mountpoint", "letra", "unidade"]
                )
                return str(dev_id) if dev_id is not None else f"Volume {indice}"
            return str(item)

        if caminho_norm == ["discos", "discos_fisicos"]:
            if isinstance(item, dict):
                modelo = self._buscar_campo(
                    item, ["model", "modelo", "name", "descricao"]
                )
                return str(modelo) if modelo is not None else f"Disco {indice}"
            return str(item)

        return None

    def _eh_campo_tamanho(self, caminho_ou_chave):
        norm = self._normalizar_chave(caminho_ou_chave)
        termos = (
            "byte",
            "bytes",
            "_kb",
            "_mb",
            "_gb",
            "_tb",
            "tamanho",
            "capacidade",
            "livre",
            "usado",
            "espaco",
            "memoria",
            "ram",
            "disco",
            "volume",
            "rx_total",
            "tx_total",
        )
        return any(t in norm for t in termos)
    
#TODO: desabilitada a formatação de valores no resumo pois estão sendo formatadas erradas. precis corrigir.
    def _formatar_valor_resumo(self, rotulo, valor):
        # if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        #     if self._eh_campo_tamanho(rotulo):
        #         return _formatar_tamanho_bytes(valor)
        # return self._fmt_num(valor)
        return valor

    def _achatar_resumo(self, resumo, prefixo=""):
        if not resumo:
            return []
        if not isinstance(resumo, dict):
            rotulo = prefixo or "Valor"
            return [(rotulo, self._formatar_valor_resumo(rotulo, resumo))]

        itens = []
        for chave, valor in resumo.items():
            rotulo = f"{prefixo}.{chave}" if prefixo else str(chave)
            if isinstance(valor, dict):
                itens.extend(self._achatar_resumo(valor, prefixo=rotulo))
            elif isinstance(valor, list):
                texto_lista = (
                    ", ".join(
                        self._formatar_valor_resumo(rotulo, x) for x in valor
                    )
                    if valor
                    else "-"
                )
                itens.append((rotulo, texto_lista))
            else:
                itens.append((rotulo, self._formatar_valor_resumo(rotulo, valor)))
        return itens

    def get_texto_chave(chave :str) -> str:
        return chave

    def _inserir_no_tree_pc(self, tree, pai, valor, caminho):
        # temp_lst= []
        if isinstance(valor, dict):
            for chave, subvalor in valor.items():
                
                if chave.lower() in ( 'mediatype'  ):
                    stop=""

                novo_caminho = caminho + [str(chave)]
                if isinstance(subvalor, (dict, list)):
                    chave = _get_label_pc(chave)
                    no = tree.insert(pai, tk.END, text=str(chave), values=("",))
                    self._inserir_no_tree_pc(tree, no, subvalor, novo_caminho)
                else:
                    print(f"chave: {chave} >> valor: {str(subvalor)} ({type(subvalor)})")
                    # temp_lst.append(chave)

                    caminho_completo = ".".join(novo_caminho)



                    if isinstance(subvalor, bool):
                        stop=""
                    else:
                        texto_val = _format_value(chave, subvalor)

                    # if isinstance(subvalor, (int, float)) and not isinstance(subvalor, bool) and self._eh_campo_tamanho(caminho_completo):
                    #     texto_val = _formatar_tamanho_bytes(subvalor)
                    # else: 
                    #     texto_val = str(subvalor)


                    chave = _get_label_pc(chave)
                    # TODO: criar função _FORMAT_VALUE() para formatar valor por label.
                    tree.insert(pai, tk.END, text=str(chave), values=(texto_val,))
            stop=""
        elif isinstance(valor, list):
            caminho_norm = [self._normalizar_chave(c) for c in caminho]
            for idx, item in enumerate(valor):
                rotulo_especial = self._rotulo_item_lista_especial(
                    caminho_norm, item, idx
                )
                if rotulo_especial is not None:
                    novo_caminho = caminho + [rotulo_especial]
                    if isinstance(item, (dict, list)):
                        no = tree.insert(
                            pai, tk.END, text=rotulo_especial, values=("",)
                        )
                        self._inserir_no_tree_pc(tree, no, item, novo_caminho)
                    else:
                        caminho_completo = ".".join(novo_caminho)
                        if isinstance(item, (int, float)) and not isinstance(
                            item, bool
                        ) and self._eh_campo_tamanho(caminho_completo):
                            texto_val = _formatar_tamanho_bytes(item)
                        else:
                            texto_val = str(item)

                        # temp_lst.append(chave)

                        tree.insert(
                            pai, tk.END, text=rotulo_especial, values=(texto_val,)
                        )
                else:
                    novo_caminho = caminho + [f"[{idx}]"]
                    if isinstance(item, (dict, list)):
                        no = tree.insert(pai, tk.END, text=f"[{idx}]", values=("",))
                        self._inserir_no_tree_pc(tree, no, item, novo_caminho)
                    else:
                        caminho_completo = ".".join(novo_caminho)
                        if isinstance(item, (int, float)) and not isinstance(
                            item, bool
                        ) and self._eh_campo_tamanho(caminho_completo):
                            texto_val = _formatar_tamanho_bytes(item)
                        else:
                            texto_val = str(item)
                        tree.insert(
                            pai, tk.END, text=f"[{idx}]", values=(texto_val,)
                        )
            stop=""
        else:
            caminho_completo = ".".join(caminho)
            if isinstance(valor, (int, float)) and not isinstance(
                valor, bool
            ) and self._eh_campo_tamanho(caminho_completo):
                texto_val = _formatar_tamanho_bytes(valor)
            else:
                texto_val = str(valor)
            tree.insert(pai, tk.END, text="valor", values=(texto_val,))

    def _preencher_json_bruto(self, conteudo_bruto):
        self._escrever_texto(self.ui.txt_json_bruto, conteudo_bruto)

    def _escrever_texto(self, widget_text, texto):
        widget_text.configure(state=tk.NORMAL)
        widget_text.delete("1.0", tk.END)
        widget_text.insert("1.0", texto)
        widget_text.configure(state=tk.DISABLED)

    def _fmt_num(self, valor):
        if valor is None:
            return "-"
        return str(valor)
    





# import json
# import os
# import tkinter as tk
# from tkinter import filedialog, messagebox
# import unicodedata


# class FormDadosEvents:

#     def __init__(self, ui):
#         self.ui = ui
#         self.dados_json = None

#     def on_abrir_json(self):
#         caminho = filedialog.askopenfilename(
#             parent=self.ui,
#             title="Selecionar arquivo JSON da sessão",
#             filetypes=[("Arquivos JSON", "*.json"), ("Todos os arquivos", "*.*")],
#         )
#         if caminho:
#             self.carregar_json(caminho)

#     def on_fechar(self):
#         self.ui.destroy()

#     def on_filtrar_amostras(self):
#         if not isinstance(self.dados_json, dict):
#             return
#         amostras = self.dados_json.get("amostras") or []
#         apenas_marcadas = self.ui.var_apenas_marcadas.get()
#         self._preencher_amostras(amostras, apenas_marcadas=apenas_marcadas)

#     def carregar_json(self, caminho_json):
#         if not caminho_json or not os.path.exists(caminho_json):
#             messagebox.showwarning(
#                 "Arquivo não encontrado",
#                 f"Não foi possível localizar o arquivo:\n{caminho_json}",
#                 parent=self.ui,
#             )
#             return

#         try:
#             with open(caminho_json, "r", encoding="utf-8") as f:
#                 conteudo_bruto = f.read()
#             dados = json.loads(conteudo_bruto)
#         except Exception as exc:
#             messagebox.showerror(
#                 "Erro ao ler JSON",
#                 f"Falha ao carregar o arquivo JSON:\n{exc}",
#                 parent=self.ui,
#             )
#             return

#         self.dados_json = dados if isinstance(dados, dict) else {}
#         self.ui.lbl_arquivo.config(text=os.path.abspath(caminho_json))

#         self._preencher_cabecalho(self.dados_json)
#         self._preencher_resumos(self.dados_json)

#         amostras = self.dados_json.get("amostras") or []
#         self._preencher_amostras(
#             amostras, apenas_marcadas=self.ui.var_apenas_marcadas.get()
#         )

#         dados_pc = self.dados_json.get("dados_pc")
#         self._preencher_dados_pc(dados_pc)

#         self._preencher_json_bruto(conteudo_bruto)

#     def _normalizar_chave(self, chave):
#         texto = str(chave).strip().lower()
#         sem_acento = "".join(
#             ch
#             for ch in unicodedata.normalize("NFD", texto)
#             if unicodedata.category(ch) != "Mn"
#         )
#         return sem_acento.replace(" ", "_").replace("-", "_")

#     def _buscar_campo(self, dicionario, candidatos):
#         if not isinstance(dicionario, dict):
#             return None

#         alvos_norm = [self._normalizar_chave(c) for c in candidatos]

#         mapa_atual = {
#             self._normalizar_chave(k): v for k, v in dicionario.items()
#         }
#         for alvo in alvos_norm:
#             if alvo in mapa_atual and mapa_atual[alvo] not in (None, ""):
#                 return mapa_atual[alvo]

#         for valor in dicionario.values():
#             if isinstance(valor, dict):
#                 encontrado = self._buscar_campo(valor, candidatos)
#                 if encontrado not in (None, ""):
#                     return encontrado

#         return None

#     def _preencher_cabecalho(self, dados):
#         id_sessao = self._buscar_campo(
#             dados, ["id_sessao", "sessao_id", "id"]
#         ) or "-"

#         inicio = (
#             self._buscar_campo(
#                 dados, ["inicio_iso", "timestamp_inicio", "inicio", "data_inicio"]
#             )
#             or "-"
#         )
#         fim = (
#             self._buscar_campo(
#                 dados, ["fim_iso", "timestamp_fim", "fim", "data_fim"]
#             )
#             or "-"
#         )
#         periodo = (
#             f"{inicio}  ->  {fim}"
#             if (inicio != "-" or fim != "-")
#             else "Sessão interrompida / sem data"
#         )

#         interface = (
#             self._buscar_campo(
#                 dados,
#                 [
#                     "interface_alvo",
#                     "nome_interface",
#                     "interface",
#                     "rede_interface",
#                     "adaptador",
#                     "name",
#                 ],
#             )
#             or "-"
#         )

#         destino = (
#             self._buscar_campo(
#                 dados,
#                 [
#                     "destino_alvo",
#                     "destino",
#                     "ip",
#                     "ip_destino",
#                     "ip_alvo",
#                     "alvo_ip",
#                     "host_ip",
#                 ],
#             )
#             or "-"
#         )

#         aviso_enlace = (
#             self._buscar_campo(
#                 dados,
#                 [
#                     "aviso_enlace",
#                     "aviso_link",
#                     "status_enlace",
#                     "enlace",
#                     "velocidade_enlace",
#                 ],
#             )
#             or "Sem aviso"
#         )

#         erro_ip = self._buscar_campo(dados, ["erro_ip"])
#         erro_dns = self._buscar_campo(dados, ["erro_dns"])

#         host_dns = self._buscar_campo(
#             dados,
#             [
#                 "host_dns",
#                 "dns_alvo",
#                 "dns",
#                 "alvo_dns",
#                 "servidor_dns",
#                 "dns_host",
#                 "nome_dns",
#             ],
#         )
#         if not host_dns:
#             host_dns = "Não gravado no JSON" if not erro_dns else "-"

#         alvo = f"{destino} / {host_dns}"

#         if erro_ip:
#             status_dns = f"ERRO IP: {erro_ip}"
#         elif erro_dns:
#             status_dns = f"Aviso DNS: {erro_dns}"
#         else:
#             status_dns = "OK"

#         self.ui.lbl_id_sessao.config(text=str(id_sessao))
#         self.ui.lbl_periodo.config(text=str(periodo))
#         self.ui.lbl_interface.config(text=str(interface))
#         self.ui.lbl_alvo.config(text=str(alvo))
#         self.ui.lbl_aviso_enlace.config(text=str(aviso_enlace))
#         self.ui.lbl_erro_dns.config(text=str(status_dns))

#     def _preencher_resumos(self, dados):
#         tree = self.ui.tree_resumo
#         for item in tree.get_children():
#             tree.delete(item)

#         resumo_geral = dados.get("resumo")
#         resumo_analise = dados.get("resumo_analise")

#         linhas_geral = self._achatar_resumo(resumo_geral)
#         linhas_analise = self._achatar_resumo(resumo_analise)

#         if not linhas_geral and not linhas_analise:
#             tree.insert(
#                 "",
#                 tk.END,
#                 values=(
#                     "Resumo não disponível",
#                     "-",
#                     "Nenhuma amostra marcada para análise",
#                 ),
#             )
#             return

#         ordem_metricas = []
#         for chave, _ in linhas_geral:
#             if chave not in ordem_metricas:
#                 ordem_metricas.append(chave)
#         for chave, _ in linhas_analise:
#             if chave not in ordem_metricas:
#                 ordem_metricas.append(chave)

#         mapa_geral = dict(linhas_geral)
#         mapa_analise = dict(linhas_analise)

#         for metrica in ordem_metricas:
#             val_geral = mapa_geral.get(metrica, "-")
#             val_analise = mapa_analise.get(
#                 metrica,
#                 "-" if resumo_analise else "Sem amostras marcadas",
#             )
#             tree.insert("", tk.END, values=(metrica, val_geral, val_analise))

#     def _achatar_resumo(self, resumo, prefixo=""):
#         if not resumo:
#             return []
#         if not isinstance(resumo, dict):
#             rotulo = prefixo or "Valor"
#             return [(rotulo, self._fmt_num(resumo))]

#         itens = []
#         for chave, valor in resumo.items():
#             rotulo = f"{prefixo}.{chave}" if prefixo else str(chave)
#             if isinstance(valor, dict):
#                 itens.extend(self._achatar_resumo(valor, prefixo=rotulo))
#             elif isinstance(valor, list):
#                 texto_lista = (
#                     ", ".join(self._fmt_num(x) for x in valor) if valor else "-"
#                 )
#                 itens.append((rotulo, texto_lista))
#             else:
#                 itens.append((rotulo, self._fmt_num(valor)))
#         return itens

#     def _preencher_amostras(self, amostras, apenas_marcadas=False):
#         tree = self.ui.tree_amostras
#         for item in tree.get_children():
#             tree.delete(item)

#         lista_filtrada = [
#             a for a in amostras if (not apenas_marcadas or a.get("marcada") is True)
#         ]

#         for amostra in lista_filtrada:
#             marcada_bool = amostra.get("marcada") is True
#             valores = (
#                 amostra.get("timestamp", "-"),
#                 "Sim" if marcada_bool else "Não",
#                 self._fmt_num(amostra.get("rx_mbps")),
#                 self._fmt_num(amostra.get("tx_mbps")),
#                 self._fmt_num(amostra.get("ping_ms")),
#                 self._fmt_num(amostra.get("jitter_ms")),
#                 self._fmt_num(amostra.get("perda_pct")),
#                 self._fmt_num(amostra.get("dns_ms")),
#             )
#             tags = ("marcada",) if marcada_bool else ()
#             tree.insert("", tk.END, values=valores, tags=tags)

#         total_marcadas = sum(1 for a in amostras if a.get("marcada") is True)
#         self.ui.lbl_contagem_amostras.config(
#             text=(
#                 f"Exibindo {len(lista_filtrada)} de {len(amostras)} amostras"
#                 f" ({total_marcadas} marcadas)"
#             )
#         )

#     def _preencher_dados_pc(self, dados_pc):
#         tree = self.ui.tree_dados_pc
#         for item in tree.get_children():
#             tree.delete(item)

#         if not dados_pc:
#             tree.insert("", tk.END, text="dados_pc", values=("Não disponível",))
#             return

#         self._inserir_no_tree_pc(tree, "", dados_pc, caminho=[])

#     def _rotulo_item_lista_especial(self, caminho_norm, item, indice):
#         if caminho_norm == ["cpu", "processadores"]:
#             if isinstance(item, dict):
#                 nome = self._buscar_campo(
#                     item, ["name", "nome", "processor", "descricao"]
#                 )
#                 return str(nome) if nome is not None else f"Processador {indice}"
#             return str(item)

#         if caminho_norm == ["memoria", "pentes"]:
#             if isinstance(item, dict):
#                 locator = self._buscar_campo(
#                     item, ["device_locator", "locator", "slot", "banco"]
#                 )
#                 return str(locator) if locator is not None else f"Pente {indice}"
#             return str(item)

#         if caminho_norm == ["discos", "volumes"]:
#             if isinstance(item, dict):
#                 dev_id = self._buscar_campo(
#                     item, ["device_id", "volume", "mountpoint", "letra", "unidade"]
#                 )
#                 return str(dev_id) if dev_id is not None else f"Volume {indice}"
#             return str(item)

#         if caminho_norm == ["discos", "discos_fisicos"]:
#             if isinstance(item, dict):
#                 modelo = self._buscar_campo(
#                     item, ["model", "modelo", "name", "descricao"]
#                 )
#                 return str(modelo) if modelo is not None else f"Disco {indice}"
#             return str(item)

#         return None

#     def _inserir_no_tree_pc(self, tree, pai, valor, caminho):
#         if isinstance(valor, dict):
#             for chave, subvalor in valor.items():
#                 novo_caminho = caminho + [str(chave)]
#                 if isinstance(subvalor, (dict, list)):
#                     no = tree.insert(pai, tk.END, text=str(chave), values=("",))
#                     self._inserir_no_tree_pc(tree, no, subvalor, novo_caminho)
#                 else:
#                     tree.insert(
#                         pai, tk.END, text=str(chave), values=(str(subvalor),)
#                     )
#         elif isinstance(valor, list):
#             caminho_norm = [self._normalizar_chave(c) for c in caminho]
#             for idx, item in enumerate(valor):
#                 rotulo_especial = self._rotulo_item_lista_especial(
#                     caminho_norm, item, idx
#                 )
#                 if rotulo_especial is not None:
#                     if isinstance(item, (dict, list)):
#                         no = tree.insert(
#                             pai, tk.END, text=rotulo_especial, values=("",)
#                         )
#                         self._inserir_no_tree_pc(
#                             tree, no, item, caminho + [rotulo_especial]
#                         )
#                     else:
#                         tree.insert(
#                             pai, tk.END, text=rotulo_especial, values=(str(item),)
#                         )
#                 else:
#                     if isinstance(item, (dict, list)):
#                         no = tree.insert(pai, tk.END, text=f"[{idx}]", values=("",))
#                         self._inserir_no_tree_pc(
#                             tree, no, item, caminho + [str(idx)]
#                         )
#                     else:
#                         tree.insert(
#                             pai, tk.END, text=f"[{idx}]", values=(str(item),)
#                         )
#         else:
#             tree.insert(pai, tk.END, text="valor", values=(str(valor),))

#     def _preencher_json_bruto(self, conteudo_bruto):
#         self._escrever_texto(self.ui.txt_json_bruto, conteudo_bruto)

#     def _escrever_texto(self, widget_text, texto):
#         widget_text.configure(state=tk.NORMAL)
#         widget_text.delete("1.0", tk.END)
#         widget_text.insert("1.0", texto)
#         widget_text.configure(state=tk.DISABLED)

#     def _fmt_num(self, valor):
#         if valor is None:
#             return "-"
#         return str(valor)


    




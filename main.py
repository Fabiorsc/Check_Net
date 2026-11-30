from form_main import FormMain

if __name__ == "__main__":
  app = FormMain()
  app.mainloop()


# import datetime
# import json
# import os
# from info_pc import coletar_dados_pc
# from metricas_rede import  resolver_e_validar_alvo
# from net_interface import  escolher_interface_interativa
# from sessao_monitoramento import SessaoMonitoramento



# if __name__ == "__main__":
#   sessao = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
#   interface_alvo = escolher_interface_interativa(apenas_ativas=False)
#   if not interface_alvo:
#     print("Nenhuma interface de rede encontrada.")
#     raise SystemExit(1)

#   validacao = resolver_e_validar_alvo(
#       ip_informado="10.201.200.204",
#       dns_informado=None,
#   )

#   if validacao["erro_ip"] is not None:
#     print(f"Erro: {validacao['erro_ip']}")
#     dados_aborto = {
#         "id_sessao": sessao,
#         "erro_ip": validacao["erro_ip"],
#         "dados_pc": coletar_dados_pc(),
#     }
#     caminho_erro = f"sessao_{sessao}_erro.json"
#     with open(caminho_erro, "w", encoding="utf-8") as f:
#       json.dump(dados_aborto, f, ensure_ascii=False, indent=2)
#     print("Salvo em:", os.path.abspath(caminho_erro))
#     raise SystemExit(1)

#   if validacao["dns"] is None and validacao["erro_dns"] is not None:
#     print(f"Aviso: {validacao['erro_dns']}")

#   monitor = SessaoMonitoramento(
#       id_sessao=sessao,
#       nome_interface=interface_alvo,
#       destino=validacao["ip"],
#       host_dns=validacao["dns"],
#       erro_dns=validacao["erro_dns"],
#   )

#   arquivo_sessao = monitor.executar(intervalo=2.0, amostras=None)
#   print("Salvo em:", os.path.abspath(arquivo_sessao))
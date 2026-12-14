# CheckNet

**Monitoramento e análise de desempenho de redes no Windows, desenvolvido em Python.**

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-blue?logo=windows&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-Tkinter-orange)
![PowerShell](https://img.shields.io/badge/Integration-PowerShell-5391FE?logo=powershell&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

O CheckNet é uma aplicação desktop para monitoramento de desempenho de interfaces de rede, análise de conectividade e coleta de informações do ambiente computacional.

A ferramenta reúne métricas de comunicação, estatísticas de tráfego e informações de hardware e sistema operacional em sessões de monitoramento estruturadas, permitindo consultar os resultados posteriormente e comparar indicadores de períodos específicos.

## Funcionalidades

- **Monitoramento de tráfego:** coleta de bytes recebidos e enviados pela interface de rede e cálculo das taxas de transferência em Mbps.
- **Análise de conectividade:** medição de latência (Ping), variação de latência (Jitter) e perda de pacotes.
- **Resolução DNS:** validação de endereços IP e nomes DNS, incluindo medição do tempo de resolução.
- **Diagnóstico de rede:** coleta de configurações de adaptadores, informações de IP, tabela de rotas e rastreamento inicial da rota até o destino.
- **Análise de enlace:** comparação entre a velocidade negociada e as capacidades informadas pelo adaptador de rede, identificando possíveis limitações.
- **Inventário do computador:** coleta de informações sobre sistema operacional, processadores, memória física, volumes e discos.
- **Marcação de análise:** identificação de períodos específicos durante o monitoramento para geração de resumos independentes.
- **Relatórios de sessão:** armazenamento dos dados coletados em JSON, com informações de contexto, amostras e indicadores consolidados.

## Destaques técnicos

O projeto utiliza recursos nativos do Python e do Windows, sem dependências de bibliotecas Python de terceiros.

| Tecnologia / Recurso | Aplicação no projeto |
|---|---|
| **Tkinter / ttk** | Construção da interface gráfica desktop, com componentes, abas e visualização dos resultados. |
| **PowerShell** | Integração com recursos de gerenciamento de rede e hardware do Windows. |
| **WMI / CIM** | Consulta estruturada de informações do sistema operacional, processadores, memória e dispositivos de armazenamento. |
| **subprocess** | Execução controlada de comandos do Windows, com captura de saída, tratamento de codificação e timeout. |
| **threading / Event / Lock** | Execução do monitoramento em segundo plano, controle de encerramento e sincronização de estados. |
| **socket** | Resolução de nomes, consultas DNS e validação de endereços de rede. |
| **JSON** | Persistência estruturada das sessões e intercâmbio dos dados coletados. |
| **time.perf_counter()** | Medição de intervalos com relógio monotônico para cálculo das taxas de transferência e latências. |

### Integração com o Windows

Um dos aspectos centrais do CheckNet é a utilização de interfaces e ferramentas já disponíveis no Windows, evitando a necessidade de instalar bibliotecas externas para acessar informações do sistema.

Entre os recursos utilizados estão:

- `Get-NetAdapter`: identificação e consulta dos adaptadores de rede.
- `Get-NetAdapterStatistics`: obtenção das estatísticas de tráfego.
- `Get-NetAdapterAdvancedProperty`: consulta das propriedades avançadas dos adaptadores.
- `Get-CimInstance`: coleta de informações de hardware e sistema operacional.
- `ipconfig`, `route` e `tracert`: diagnóstico da configuração e do caminho de rede.

A integração é centralizada em uma camada de execução de comandos, responsável por capturar as saídas e disponibilizá-las ao restante da aplicação.

## Armazenamento e análise dos resultados

Cada execução gera um arquivo JSON contendo o contexto da sessão, as informações do computador, os dados de rede e as amostras coletadas durante o monitoramento.

Os resultados incluem indicadores consolidados, como média e valor máximo, além da quantidade de amostras válidas por métrica.

A aplicação também permite:

- Consultar os resultados completos de uma sessão.
- Visualizar individualmente as amostras coletadas.
- Filtrar as amostras identificadas durante períodos de análise.
- Consultar os dados originais no formato JSON.

Esse formato permite preservar os dados coletados e realizar análises posteriores sem depender de uma conexão com serviços externos.

## Requisitos

- Windows com suporte aos comandos e módulos PowerShell utilizados pelo projeto.
- Python 3.10 ou superior.
- Instalação do Python com suporte ao Tkinter.

**Dependências externas:** nenhuma. O projeto utiliza exclusivamente a biblioteca padrão do Python e recursos nativos do Windows.

## Instalação e execução

Clone o repositório:

```bash
git clone https://github.com/Fabiorsc/Check_Net.git
cd Check_Net
```

Crie e ative um ambiente virtual:

```bash
python -m venv .venv
```

No Windows (CMD):

```bat
.venv\\Scripts\\activate
```

Execute a aplicação:

```bash
python main.py
```

Não é necessário executar `pip install` para instalar dependências do projeto.

## Licença

Este projeto está licenciado sob a [MIT License](LICENSE).

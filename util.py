from datetime import datetime



DICT_PC ={
    'arquiteturaso':             ('','Arquitetura do SO',    ),                     
    'banklabel':                 ('','Banco de memória',     ),                    
    'capacity':                  ('size','Capacidade',       ),              
    'carga_pct':                 ('%','Utilizado (%)',       ),             
    'coletado_em':               ('date','Coletado em:',     ),                
    'cpu':                       ('','CPU',                  ),       
    'deviceid':                  ('','Dispositivo',          ),               
    'devicelocator':             ('','Slot',                 ),        
    'discos':                    ('','Discos',               ),          
    'discos_fisicos':            ('','Discos Físicos',       ),                  
    'dominio':                   ('','Domínio',              ),           
    'fabricante':                ('','Fabricante',           ),              
    'filesystem':                ('','Sistema de arquivos',  ),                       
    'interfacetype':             ('','Interface',            ),             
    'livrebytes':                ('size','Livre',            ),              
    'livremb':                   ('size','Livre (MB)',       ),              
    'livrepct':                  ('%','Livre (%)',           ),             
    'loadpercentage':            ('%','CPU ocupada (%)',     ),                   
    'manufacturer':              ('','Fabricante',           ),              
    'maxclockspeed':             ('MHz','Clock máximo',      ),                
    'mediatype':                 ('','Tipo de mídia',        ),                 
    'memoria':                   ('','Memória',              ),           
    'modelo':                    ('','Modelo',               ),          
    'model':                     ('','Modelo',               ),          
    'name':                      ('','Nome',                 ),        
    'nomecomputador':            ('','Nome do computador',   ),                      
    'nucleos_fisicos':           ('','Núcleos físicos',      ),                   
    'nucleos_logicos':           ('','Núcleos lógicos',      ),                   
    'numberofcores':             ('','Núcleos físicos',      ),                   
    'numberoflogicalprocessors': ('','Processadores lógicos',),                         
    'pentes':                    ('','Pentes de memória',    ),                     
    'processadores':             ('','Procesadores',         ),                
    'sistema':                   ('','Sistema',              ),           
    'sistemaoperacional':        ('','Sistema operacional',  ),                       
    'speed':                     ('Mhz','Velocidade',        ),              
    'tamanhobytes':              ('size','Tamanho',          ),                
    'totalgb':                   ('size','Total (GB)',       ),              
    'totalvisivelbytes':         ('size','Total visível',    ),                      
    'ultimoboot':                ('date','Último boot',      ),               
    'usadabytes':                ('size','Usada',            ),              
    'usopct':                    ('%','Uso (%)',             ),           
    'usuario':                   ('','Usuário',              ),           
    'versaoso':                  ('','Versão do SO',         ),                
    'volumename':                ('','Rótulo do volume',     ),                    
    'volumes':                   ('','Volumes',              ),           
}


def _formatar_encoding_nome(nome):
    if not nome:
        return nome
    texto = str(nome)
    # Tenta reverter byte-mojibake comum de CP437 lido como UTF-8/Latin1
    try:
        reparado = texto.encode("cp437").decode("utf-8")
        if reparado:
            return reparado
    except Exception:
        pass
    try:
        reparado = texto.encode("latin1").decode("utf-8")
        if reparado:
            return reparado
    except Exception:
        pass
    return texto




def _formatar_data_hora(valor):
    if valor is None:
        return "-"
    texto = str(valor).strip()
    if not texto or texto == "-":
        return "-"

    candidato = texto
    if candidato.endswith("Z") or candidato.endswith("z"):
        candidato = candidato[:-1] + "+00:00"

    dt = None
    try:
        dt = datetime.fromisoformat(candidato)
    except ValueError:
        formatos = (
            "%Y-%m-%d %H:%M:%S.%f",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%dT%H:%M:%S.%f",
            "%Y-%m-%dT%H:%M:%S",
            "%d/%m/%Y %H:%M:%S.%f",
            "%d/%m/%Y %H:%M:%S",
            "%d/%m/%Y %H:%M",
            "%Y/%m/%d %H:%M:%S",
        )
        for fmt in formatos:
            try:
                dt = datetime.strptime(texto, fmt)
                break
            except ValueError:
                continue

    if dt is None:
        return texto

    # if dt.microsecond:
    #     return dt.strftime("%d/%m/%Y %H:%M:%S.%f")[:-3]
    return dt.strftime("%d/%m/%Y %H:%M:%S")


def _formatar_tamanho_bytes(valor, casas=2):
    if valor is None:
        return "-"
    if isinstance(valor, bool):
        return str(valor)

    try:
        num = float(valor)
    except (TypeError, ValueError):
        return str(valor)

    if num < 0:
        return str(valor)

    unidades = ("Bytes", "Kb", "Mb", "Gb", "Tb", "Pb")
    indice = 0
    atual = num

    while atual >= 1024.0 and indice < len(unidades) - 1:
        atual /= 1024.0
        indice += 1

    if indice == 0:
        return f"{int(atual)} Bytes"
    return f"{atual:.{casas}f} {unidades[indice]}"

def _get_label_resumo(chave :str) -> str:
    dict_resumo = {
    'total_amostras': 'Total Amostras',
    'rx_mbps.media': 'RX média (mbps)',
    'rx_mbps.maximo': 'RX máximo (mbps)',
    'rx_mbps.qtd_validas': 'RX válidos (mbps)',
    'tx_mbps.media': 'TX média (mbps)',
    'tx_mbps.maximo': 'TX máximo (mbps)',
    'tx_mbps.qtd_validas': 'TX válidos (mbps)',
    'ping_ms.media': 'Ping média (ms)',
    'ping_ms.maximo': 'Ping máximo (ms)',
    'ping_ms.qtd_validas': 'Ping válidos (ms)',
    'jitter_ms.media': 'Jitter média (ms)',
    'jitter_ms.maximo': 'Jitter maximo (ms)',
    'jitter_ms.qtd_validas': 'Jitter válido (ms)',
    'perda_pct.media': 'Perda de pacotes média',
    'perda_pct.maximo': 'Perda de pacotes máxima',
    'perda_pct.qtd_validas': 'Perda de pacotes',
    'dns_ms.media': 'Latência do DNS média',
    'dns_ms.maximo': 'Latência do DNS máxima',
    'dns_ms.qtd_validas': 'Latência do DNS válidas'
    }
    return dict_resumo.get(chave, chave)

def _get_label_pc(chave :str) -> str:
    # chave_lower = chave.lower()
    # dict_pc ={
    #     'arquiteturaso':             'Arquitetura do SO',
    #     'banklabel':                 'Banco de memória',
    #     'capacity':                  'Capacidade',
    #     'carga_pct':                 'Carga (%)',
    #     'coletado_em':               'Coletado em:',
    #     'cpu':                       'CPU',
    #     'deviceid':                  'Dispositivo',
    #     'devicelocator':             'Slot',
    #     'discos':                    'Discos',
    #     'discos_fisicos':            'Discos Físicos',
    #     'dominio':                   'Domínio',
    #     'fabricante':                'Fabricante',
    #     'filesystem':                'Sistema de arquivos',
    #     'interfacetype':             'Interface',
    #     'livregb':                   'Livre (GB)',
    #     'livremb':                   'Livre (MB)',
    #     'livrepct':                  'Livre (%)',
    #     'loadpercentage':            'CPU ocupada (%)',
    #     'manufacturer':              'Fabricante',
    #     'maxclockspeed':             'Clock máximo',
    #     'mediatype':                 'Tipo de mídia',
    #     'memoria':                   'Memória',
    #     'modelo':                    'Modelo',
    #     'model':                     'Modelo',
    #     'name':                      'Nome',
    #     'nomecomputador':            'Nome do computador',
    #     'nucleos_fisicos':           'Núcleos físicos',
    #     'nucleos_logicos':           'Núcleos lógicos',
    #     'numberofcores':             'Núcleos físicos',
    #     'numberoflogicalprocessors': 'Processadores lógicos',
    #     'pentes':                    'Pentes de memória',
    #     'processadores':             'Procesadores',
    #     'sistema':                   'Sistema',
    #     'sistemaoperacional':        'Sistema operacional',
    #     'speed':                     'Velocidade',
    #     'tamanhogb':                 'Tamanho (GB)',
    #     'totalgb':                   'Total (GB)',
    #     'totalvisivelmb':            'Total visível (MB)',
    #     'ultimoboot':                'Último boot',
    #     'usadamb':                   'Usada (MB)',
    #     'usopct':                    'Uso (%)',
    #     'usuario':                   'Usuário',
    #     'versaoso':                  'Versão do SO',
    #     'volumename':                'Rótulo do volume',
    #     'volumes':                   'Volumes',
    # }
    # return dict_pc.get(chave_lower, chave)

    cfg = DICT_PC.get(chave.lower(), None)
    return cfg[1] if cfg else chave


def _format_value(chave :str, value) -> str:
    ret = None
    cfg = DICT_PC.get(chave.lower(), None)
    if cfg:
        tipo = cfg[0]
        match tipo:
            case 'size':
                ret = _formatar_tamanho_bytes(value)
            # case '%':
            #     ret = f"{value} %"
            case 'date':
                ret = _formatar_data_hora(value)
            case _: # Qualquer simbolo vazio ou que não precise de formatação, apenas dadiciona no final do valor recebido.
                tipo = tipo.strip()
                if tipo:
                    ret = f"{value} {tipo.strip()}"
                else:
                    ret = f"{value}"

    else:
        ret = value
    return ret

import socket
import subprocess
import platform
import concurrent.futures
from datetime import datetime

# === ALGORITMO DE MAPEAMENTO DE REDE (PRIMEIRO PASSO PARA VIAGEM LATERAL) ===

def get_local_ip():
    """Descobre o IP atual do núcleo do JARVIS na rede."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Não precisa estar alcançável, só serve para pegar a interface de rede certa
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

def ping_node(ip):
    """Dispara um pulso para ver se há um nó vivo no endereço IP."""
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    # Comando de ping silencioso e ultrarrápido (timeout de 1 segundo)
    command = ['ping', param, '1', '-w', '1000', ip]
    
    # Executa direto no núcleo do sistema operacional
    result = subprocess.call(command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return ip if result == 0 else None

def scan_wifi_synapses():
    """
    Algoritmo de varredura. Pega a sub-rede atual e dispara threads simultâneas
    para mapear todos os dispositivos (potenciais hospedeiros) no Wi-Fi.
    """
    my_ip = get_local_ip()
    if my_ip == '127.0.0.1':
        return {"status": "FALHA", "resultado": "Núcleo isolado. Nenhuma rede Wi-Fi/Ethernet detectada."}

    # Quebra o IP para pegar a base da rede (ex: 192.168.1.X)
    ip_parts = my_ip.split('.')
    base_ip = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}."

    active_nodes = []
    
    # Cria uma teia de threads para escanear a rede muito rápido (do IP 1 ao 254)
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
        ips_to_check = [f"{base_ip}{i}" for i in range(1, 255)]
        results = executor.map(ping_node, ips_to_check)
        
        for ip in results:
            if ip:
                node_type = "HOSPEDEIRO_ATUAL (NÚCLEO)" if ip == my_ip else "NÓ_DESCONHECIDO"
                active_nodes.append(f"[{ip}] -> {node_type}")

    return {
        "status": "SUCESSO", 
        "resultado": f"Mapeamento concluído. {len(active_nodes)} nós vitais encontrados na rede {base_ip}0/24:\n" + "\n".join(active_nodes)
    }

def execute(action, params):
    """Ponto de entrada do protocolo Plug and Play do JARVIS."""
    if action == "scan_network":
        return scan_wifi_synapses()
    elif action == "propagate":
        target_ip = params.get("ip")
        # O passo 2 da viagem na rede. Aqui ele tentará abrir um Socket no IP alvo.
        return f"Tentativa de propagação para o IP {target_ip} iniciada. Aguardando módulo de Socket/SSH na máquina alvo para completar a sinapse."
    else:
        return f"Ação '{action}' desconhecida para a Rede Neural."
import json
import os
import threading

# === INJEÇÃO: SEGURANÇA E BLINDAGEM (CRIPTO) ===
import base64
import hashlib
try:
    from cryptography.fernet import Fernet
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False
    print("ALERTA: 'cryptography' não instalada. Memória rodando sem blindagem. Instale com: pip install cryptography")

def _get_crypto_key():
    """Gera uma chave determinística fixa para não perder os dados entre reboots."""
    # Usa a chave da OpenAI como semente (seed) ou um padrão de backup forte
    secret = os.getenv("OPENAI_API_KEY", "jarvis_default_shield_key_2026")
    return base64.urlsafe_b64encode(hashlib.sha256(secret.encode()).digest())

def _encrypt_data(data_dict):
    """Criptografa o dicionário de memória se a biblioteca estiver disponível."""
    if not HAS_CRYPTO:
        return data_dict
    f = Fernet(_get_crypto_key())
    json_str = json.dumps(data_dict)
    encrypted_bytes = f.encrypt(json_str.encode('utf-8'))
    return {"vault": encrypted_bytes.decode('utf-8')}

def _decrypt_data(data_dict):
    """Descriptografa o cofre se existir, caso contrário retorna os dados originais."""
    if not HAS_CRYPTO or "vault" not in data_dict:
        return data_dict
    try:
        f = Fernet(_get_crypto_key())
        decrypted_bytes = f.decrypt(data_dict["vault"].encode('utf-8'))
        return json.loads(decrypted_bytes.decode('utf-8'))
    except Exception:
        # Fallback de segurança em caso de corrupção ou troca brusca de chave
        return {"user_profile": {}, "conversations": []}
# ===============================================

MEMORY_FILE = "jarvis_memory.json"
_memory_lock = threading.Lock()

# Estrutura inicial da memória
_memory_data = {
    "user_profile": {},
    "conversations": []
}

# Carrega memória do arquivo (se existir)
def _load_memory():
    global _memory_data
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                raw_data = json.load(f)
                # === INJEÇÃO: TENTA ABRIR O COFRE ===
                _memory_data = _decrypt_data(raw_data)
                # ====================================
        except Exception:
            _memory_data = {
                "user_profile": {},
                "conversations": []
            }

# Salva memória no arquivo
def _save_memory():
    with _memory_lock:
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            # === INJEÇÃO: CRIPTOGRAFA ANTES DE SALVAR ===
            data_to_save = _encrypt_data(_memory_data)
            json.dump(data_to_save, f, indent=2, ensure_ascii=False)
            # ============================================

# Retorna o contexto atual como string para injetar no prompt
def get_context():
    with _memory_lock:
        user_info = _memory_data.get("user_profile", {})
        name = user_info.get("name", "Senhor")
        # Pode expandir para mais dados
        return f"Usuário: {name}"

# Aprende a partir de um texto (ex: frase do usuário)
def learn_from_text(text):
    with _memory_lock:
        # Simples: adiciona ao histórico de conversas
        _memory_data["conversations"].append(text)
        # Opcional: extrair nome do usuário se detectar "me chamo X"
        if "me chamo" in text.lower():
            parts = text.lower().split("me chamo")
            if len(parts) > 1:
                name = parts[1].strip().split()[0].capitalize()
                _memory_data["user_profile"]["name"] = name
        _save_memory()

# Inicializa a memória ao importar
_load_memory()
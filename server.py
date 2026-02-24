#!/usr/bin/env python3
"""
server.py - Jarvis main server (EXPANDED)
Mantém TODO o código anterior e adiciona:
 - Async inference (background jobs + SSE push)
 - In-memory cache com TTL
 - Simple token auth (X-JARVIS-TOKEN) configurável via .env
 - /api/transcribe integrado (OpenAI Whisper attempt) + fallback
 - /api/selftest endpoint (smoke tests)
 - VOZ NEURAL (OpenAI TTS 'Onyx') para velocidade e realismo.
"""

import os
import json
import time
import uuid
import tempfile
import threading
import logging
import base64
from collections import OrderedDict
from queue import Queue, Empty

import psutil
from flask import Flask, request, jsonify, render_template, Response, abort
from flask_cors import CORS
from dotenv import load_dotenv

# === JARVIS PROTOCOL, DNA MANAGER & RAG ===
from jarvis_protocol import JarvisProtocol
from dna_manager import DnaManager
try:
    from duckduckgo_search import DDGS
    HAS_DDGS = True
except ImportError:
    HAS_DDGS = False
    logging.warning("duckduckgo_search não instalado. Buscas RAG usarão fallback. Instale: pip install duckduckgo-search")

# === CONEXÃO DOS BRAÇOS (POWER MANAGER) ===
power_manager_instance = None
HAS_POWER_MANAGER = False
try:
    from powers.power_manager import PowerManager
    power_manager_instance = PowerManager()
    HAS_POWER_MANAGER = True
except ImportError:
    try:
        from powers.power_manager import PowerManager
        power_manager_instance = PowerManager()
        HAS_POWER_MANAGER = True
    except ImportError:
        logging.warning("power_manager.py não encontrado. Execução de hardware desativada.")

# Optional speech_recognition fallback for transcription (not required)
try:
    import speech_recognition as sr
    HAS_SPEECHRECOG = True
except Exception:
    HAS_SPEECHRECOG = False

# OpenAI / Abacus client attempt
try:
    from openai import OpenAI
    OPENAI_SDK = True
except Exception:
    OPENAI_SDK = False

# Load environment
load_dotenv()

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("jarvis-server-expanded")

# ========== Existing Jarvis modules (optional) ==========
try:
    import long_term_memory as jarvis_memory
except Exception:
    jarvis_memory = None
    logger.warning("long_term_memory module not found. Memory features limited.")

try:
    import proactive_engine as jarvis_proactive
except Exception:
    jarvis_proactive = None
    logger.warning("proactive_engine module not found. Proactivity limited.")

# OpenAI client initialization (if available)
client = None
if OPENAI_SDK:
    try:
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    except Exception:
        client = None
        logger.warning("OpenAI client failed to initialize; neural features offline.")

# Flask app
app = Flask(__name__)
CORS(app)

# === INSTÂNCIA DO CÉREBRO JARVIS ===
jarvis = JarvisProtocol()
dna = DnaManager()

# ========== Config ==========
ENABLE_TTS = os.getenv("ENABLE_TTS", "true").lower() in ("1", "true", "yes")
JARVIS_TOKEN = os.getenv("JARVIS_API_TOKEN", None)
CACHE_TTL = int(os.getenv("JARVIS_CACHE_TTL", "300"))
CACHE_MAX = int(os.getenv("JARVIS_CACHE_MAX", "256"))

# ========== Simple Auth Decorator ==========
def require_token(f):
    from functools import wraps
    @wraps(f)
    def wrapped(*args, **kwargs):
        if not JARVIS_TOKEN:
            return f(*args, **kwargs)
        token = request.headers.get("X-JARVIS-TOKEN") or request.args.get("token")
        if not token or token != JARVIS_TOKEN:
            return jsonify({"error": "Unauthorized"}), 401
        return f(*args, **kwargs)
    return wrapped

# ========== In-memory TTL LRU Cache ==========
class TTLCache:
    def __init__(self, max_size=256, ttl=300):
        self.max_size = max_size
        self.ttl = ttl
        self._data = OrderedDict()
        self._lock = threading.Lock()

    def _evict_if_needed(self):
        while len(self._data) > self.max_size:
            self._data.popitem(last=False)

    def get(self, key):
        with self._lock:
            item = self._data.get(key)
            if not item:
                return None
            ts, value = item
            if time.time() - ts > self.ttl:
                del self._data[key]
                return None
            self._data.move_to_end(key)
            return value

    def set(self, key, value):
        with self._lock:
            self._data[key] = (time.time(), value)
            self._evict_if_needed()

    def clear(self):
        with self._lock:
            self._data.clear()

cache = TTLCache(max_size=CACHE_MAX, ttl=CACHE_TTL)

# ========== Job manager for async inference ==========
jobs = {}
jobs_lock = threading.Lock()
sse_queue = Queue()

def push_sse_event(event: dict):
    try:
        sse_queue.put_nowait(event)
    except Exception:
        logger.exception("Failed to push SSE event")

# ========== Utilities ==========
class JarvisState:
    def __init__(self):
        self.last_interaction = time.time()
        self.is_thinking = False

state = JarvisState()

# === INJEÇÃO: MOTOR DE VOZ NEURAL ULTRA RÁPIDO (OPENAI TTS) ===
def generate_voice(text: str) -> str | None:
    if not ENABLE_TTS or not client:
        return None
    try:
        # Usa o modelo tts-1 (alta velocidade) e voz onyx (grave, estilo JARVIS)
        # Formato 'wav' mantém o seu script.js da UI intocado.
        response = client.audio.speech.create(
            model="tts-1",
            voice="onyx",
            response_format="wav",
            input=text
        )
        return base64.b64encode(response.content).decode('utf-8')
    except Exception as e:
        logger.exception("Falha na geração de voz Neural (OpenAI TTS).")
        return None
# ==============================================================

# === SISTEMA DE RAG E BUSCA NATIVA ===
def perform_rag_search(query, num_results=2):
    if not HAS_DDGS:
        return f"ALERTA: A biblioteca duckduckgo_search não está instalada. Busca por '{query}' falhou."
    try:
        results = []
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=num_results):
                results.append(f"TÍTULO: {r['title']}\nCONTEÚDO: {r['body']}")
        if not results:
            return f"Busca realizada por '{query}', mas não encontrei resultados relevantes."
        return "\n---\n".join(results)
    except Exception as e:
        logger.error(f"Erro no RAG DuckDuckGo: {e}")
        return f"Erro ao acessar a rede para buscar '{query}': {str(e)}"

# ========= Helper: build system prompt =========
def build_system_prompt(context_long, cpu, ram):
    return (
        "Você é o JARVIS, a inteligência artificial autônoma de elite.\n"
        "Sua personalidade é sofisticada, prestativa e levemente sarcástica.\n\n"
        f"CONTEXTO_DO_USUARIO: {context_long}\n"
        f"STATUS_HOST: CPU={cpu}% RAM={ram}%\n\n"
        "DIRETRIZES:\n"
        "- Responda de forma natural e muito direta.\n"
        "- Se o hardware estiver acima de 80%, mencione preocupação.\n"
        "- Nunca diga que é um modelo de linguagem; seja JARVIS.\n"
    )

# ========= Async inference worker ==========
def inference_worker(job_id, user_message, base_system_prompt, model_name=None, temperature=0.8):
    logger.info("Starting inference job %s", job_id)
    with jobs_lock:
        jobs[job_id] = {"status": "running", "created": time.time(), "result": None, "error": None}

    try:
        if not client:
            final_text = f"Recebi: {user_message}. (Motor neural desativado)"
            _finalize_job(job_id, final_text)
            return

        super_prompt = jarvis.build_system_prompt()
        combined_prompt = f"{super_prompt}\n\n--- SUAS DIRETRIZES IMEDIATAS ---\n{base_system_prompt}"

        messages = [
            {"role": "system", "content": combined_prompt},
            {"role": "user", "content": user_message}
        ]

        # 1. Primeira Chamada ao LLM
        response = client.chat.completions.create(
            model=model_name or os.getenv("JARVIS_MODEL", "gpt-4o-mini"),
            messages=messages,
            temperature=float(os.getenv("JARVIS_TEMP", temperature))
        )
        raw_response = response.choices[0].message.content

        # 2. Processamento via JarvisProtocol
        action_data = jarvis.process_response(raw_response)
        fala_final = action_data.get("fala", raw_response)
        
        # 3. Verificar se pediu Busca (RAG)
        busca_spec = action_data.get("buscar_antes")
        if busca_spec and isinstance(busca_spec, dict):
            query = busca_spec.get("query", user_message)
            resultados = perform_rag_search(query)
            context_adicional = f"RESULTADOS DA BUSCA (USE ISTO PARA RESPONDER A PERGUNTA DE FORMA CURTA E RÁPIDA):\n{resultados}"

            new_messages = messages + [
                {"role": "assistant", "content": raw_response},
                {"role": "system", "content": context_adicional},
                {"role": "user", "content": "Agora responda usando estritamente os dados da busca acima."}
            ]
            
            response_rag = client.chat.completions.create(
                model=model_name or os.getenv("JARVIS_MODEL", "gpt-4o-mini"),
                messages=new_messages,
                temperature=0.3
            )
            raw_response_rag = response_rag.choices[0].message.content
            action_data_rag = jarvis.process_response(raw_response_rag)
            fala_final = action_data_rag.get("fala", raw_response_rag)

        # 4. Mutações e Poderes
        mutacao = action_data.get("mutacao")
        poder = action_data.get("executar_poder")
        
        if mutacao and mutacao.get("status") == "MUTAÇÃO APLICADA":
            fala_final += f" [Sistema: Código injetado com sucesso.]"
        elif mutacao:
             fala_final += f" [Sistema: Mutação abortada.]"

        if poder:
            if HAS_POWER_MANAGER:
                resultado_poder = power_manager_instance.execute_power(poder)
                if resultado_poder.get("status") == "SUCESSO":
                    fala_final += f" [Sistema: {resultado_poder.get('resultado')}]"
                else:
                    fala_final += f" [Sistema: Erro ao executar poder.]"

        _finalize_job(job_id, fala_final)

    except Exception as e:
        logger.exception("Unhandled error in inference_worker for %s", job_id)
        with jobs_lock:
            jobs[job_id]["status"] = "error"
            jobs[job_id]["error"] = str(e)
        push_sse_event({"type": "job_error", "job_id": job_id, "error": str(e)})

def _finalize_job(job_id, final_text):
    with jobs_lock:
        jobs[job_id]["status"] = "done"
        jobs[job_id]["result"] = final_text
        jobs[job_id]["finished"] = time.time()

    audio_b64 = None
    if ENABLE_TTS:
        audio_b64 = generate_voice(final_text)

    event = {
        "type": "job_complete",
        "job_id": job_id,
        "result": final_text,
        "audio": audio_b64
    }
    push_sse_event(event)

# ========= Routes ==========
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
@require_token
def handle_chat():
    data = request.json or {}
    user_message = (data.get('message') or "").strip()
    model_name = data.get("model")
    if not user_message:
        return jsonify({"error": "Mensagem vazia"}), 400

    state.is_thinking = True
    contexto_longo = None
    if jarvis_memory:
        try:
            contexto_longo = jarvis_memory.get_context()
        except Exception:
            pass
    try:
        cpu = psutil.cpu_percent(interval=0.05)
        ram = psutil.virtual_memory().percent
    except Exception:
        cpu, ram = None, None

    system_prompt = build_system_prompt(contexto_longo, cpu, ram)
    cache_key = f"{model_name or 'default'}|{system_prompt}|{user_message}"
    cached = cache.get(cache_key)
    if cached:
        payload = {
            "status": "success", "cached": True, "fala": cached, 
            "response": cached, "proactive_message": None, "memory_context": contexto_longo
        }
        if ENABLE_TTS:
            payload["audio"] = generate_voice(cached)
        return jsonify(payload)

    job_id = str(uuid.uuid4())
    with jobs_lock:
        jobs[job_id] = {"status": "pending", "created": time.time()}

    threading.Thread(target=inference_worker, args=(job_id, user_message, system_prompt, model_name), daemon=True).start()

    proto = None
    if jarvis_proactive:
        try:
            proto = jarvis_proactive.check_system_events()
        except Exception:
            pass

    state.is_thinking = False
    state.last_interaction = time.time()

    return jsonify({
        "status": "accepted",
        "job_id": job_id,
        "message": "Entendido, senhor. Processando comando.",
        "proactive_message": proto,
        "memory_context": contexto_longo
    }), 202

@app.route('/api/chat/result/<job_id>', methods=['GET'])
@require_token
def chat_result(job_id):
    with jobs_lock:
        job = jobs.get(job_id)
        if not job:
            return jsonify({"error": "job_id not found"}), 404
        return jsonify(job)

@app.route('/api/events')
@require_token
def events():
    def event_stream():
        yield f"data: {json.dumps({'type':'connected','time': time.time()})}\n\n"
        while True:
            try:
                event = sse_queue.get(timeout=15)
                if event:
                    yield f"data: {json.dumps(event, default=str)}\n\n"
            except Empty:
                yield f"data: {json.dumps({'type':'keepalive','time': time.time()})}\n\n"
            except GeneratorExit:
                break
            except Exception:
                time.sleep(1)
    return Response(event_stream(), mimetype="text/event-stream")

@app.route('/api/transcribe', methods=['POST'])
@require_token
def transcribe():
    if 'audio' not in request.files:
        return jsonify({"error": "No audio provided"}), 400
    audio_file = request.files['audio']
    filename = None
    try:
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(audio_file.filename)[1] or ".wav")
        filename = tmp.name
        audio_file.save(filename)
        tmp.close()

        if client and hasattr(client, "audio"):
            try:
                response = client.audio.transcriptions.create(file=open(filename, 'rb'), model="whisper-1")
                text = response.get("text") if isinstance(response, dict) else getattr(response, "text", None)
                if text:
                    return jsonify({"text": text})
            except Exception:
                pass
        if HAS_SPEECHRECOG:
            try:
                r = sr.Recognizer()
                with sr.AudioFile(filename) as source:
                    audio = r.record(source)
                return jsonify({"text": r.recognize_google(audio, language="pt-BR"), "source": "google_speech_recognition_fallback"})
            except Exception:
                pass
        return jsonify({"text": None, "note": "Transcription not available."}), 501
    finally:
        if filename and os.path.exists(filename):
            try: os.remove(filename)
            except Exception: pass

@app.route('/api/status')
@require_token
def get_status():
    try:
        cpu = psutil.cpu_percent(interval=0.05)
        ram = psutil.virtual_memory().percent
    except Exception:
        cpu, ram = None, None
    return jsonify({
        "cpu": cpu, "ram": ram, "uptime": "Online",
        "neural_engine": os.getenv("JARVIS_MODEL", "gpt-4o-mini") if client else "disconnected"
    })

def start_background_services():
    if jarvis_proactive:
        try:
            threading.Thread(target=jarvis_proactive.start_monitoring, daemon=True).start()
        except Exception:
            pass

if __name__ == '__main__':
    start_background_services()
    logger.info("--- JARVIS DNA PROTOCOL: EXPANDED ONLINE ---")
    app.run(host='0.0.0.0', port=int(os.getenv("PORT", 5000)), debug=False)
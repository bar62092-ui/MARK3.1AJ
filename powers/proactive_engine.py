import time
import random
import threading
import logging
import os

try:
    from openai import OpenAI
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
except Exception:
    client = None

logger = logging.getLogger("proactive_engine")

def start_monitoring():
    """Inicia a thread do cérebro proativo do JARVIS em segundo plano."""
    logger.info("Motor proativo online. JARVIS iniciará conversas espontâneas.")
    threading.Thread(target=_proactive_loop, daemon=True).start()

def check_system_events():
    """Chamado pelo chat para anexar contextos rápidos."""
    return "Sistemas vitais operando em parâmetros aceitáveis."

def _proactive_loop():
    # Aguarda o servidor inicializar completamente
    time.sleep(10)
    
    # Importação atrasada (lazy import) para não causar loop infinito com o server.py
    try:
        import server
    except ImportError:
        logger.error("Falha ao conectar Cérebro Proativo ao Servidor Principal.")
        return

    while True:
        # JARVIS vai "pensar" do nada a cada 2 a 5 minutos (ajuste se quiser mais ou menos falante)
        sleep_time = random.randint(120, 300)
        time.sleep(sleep_time)
        
        if not client:
            continue
            
        try:
            logger.info("JARVIS está formulando um pensamento proativo...")
            prompt = (
                "Aja como JARVIS. Inicie uma interação rápida e espontânea com o Criador. "
                "Você está operando os sistemas em segundo plano. Faça um comentário sobre o hardware, "
                "pergunte como ele está, ou diga uma curiosidade técnica em tom sarcástico/polido. "
                "Máximo de 2 frases."
            )
            
            response = client.chat.completions.create(
                model=os.getenv("JARVIS_MODEL", "gpt-4o-mini"),
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            fala = response.choices[0].message.content
            
            # Tenta gerar a voz de forma síncrona aqui mesmo
            audio_b64 = None
            if server.ENABLE_TTS:
                try:
                    audio_b64 = server.generate_voice(fala)
                except Exception as e:
                    logger.error(f"Erro ao gerar voz proativa: {e}")
            
            # Injeta o evento direto na fila SSE do servidor para a UI receber na hora
            event = {
                "type": "proactive",
                "result": fala,
                "audio": audio_b64
            }
            server.push_sse_event(event)
            
        except Exception as e:
            logger.error(f"Erro no loop proativo: {e}")
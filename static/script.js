// static/script.js - Controle HUD, Wake Word e Foco Visual

const chatLog = document.getElementById("chat-log");
const textInput = document.getElementById("text-input");
const sendBtn = document.getElementById("send-btn");
const statusIndicator = document.getElementById("jarvis-status");
const micStatus = document.getElementById("mic-status");

const audioQueue = [];
let isPlaying = false;

// Conecta à stream de eventos do Servidor (SSE)
const eventSource = new EventSource('/api/events');

eventSource.onmessage = (event) => {
    const data = JSON.parse(event.data);
    
    if (data.type === 'job_complete') {
        statusIndicator.innerText = "SYSTEM ONLINE";
        statusIndicator.style.color = "#00f3ff";
        
        // Append substitui ao invés de acumular
        appendMessage("JARVIS", data.result, "bot");
        
        if (data.audio) {
            audioQueue.push(data.audio);
            if (!isPlaying) playNextAudio();
        }
    } 
    else if (data.type === 'proactive') {
        statusIndicator.innerText = "INCOMING TRANSMISSION...";
        statusIndicator.style.color = "#ff00ff";
        
        // Zera a tela para mostrar a fala proativa
        chatLog.innerHTML = ""; 
        appendMessage("JARVIS [PROACT]", data.result, "bot");
        
        if (data.audio) {
            audioQueue.push(data.audio);
            if (!isPlaying) playNextAudio();
        }
        
        setTimeout(() => {
            statusIndicator.innerText = "SYSTEM ONLINE";
            statusIndicator.style.color = "#00f3ff";
        }, 5000);
    }
};

function playNextAudio() {
    if (audioQueue.length === 0) {
        isPlaying = false;
        return;
    }
    isPlaying = true;
    const base64Audio = audioQueue.shift();
    const audio = new Audio("data:audio/wav;base64," + base64Audio);
    audio.onended = () => playNextAudio();
    audio.play().catch(e => {
        console.error("Autoplay bloqueado.", e);
        playNextAudio();
    });
}

function appendMessage(sender, text, type) {
    // SE FOR O USUÁRIO, ZERA A TELA. Assim fica só a pergunta e a resposta atual.
    if (type === "user") {
        chatLog.innerHTML = "";
    }
    
    const msgDiv = document.createElement("div");
    msgDiv.className = `msg ${type}`;
    msgDiv.innerHTML = `<div class="sender">${sender}</div><div>${text}</div>`;
    chatLog.appendChild(msgDiv);
}

async function sendCommand(overrideText = null) {
    const text = overrideText || textInput.value.trim();
    if (!text) return;
    
    textInput.value = "";
    appendMessage("JOSIMAR", text, "user");
    
    statusIndicator.innerText = "PROCESSING OVERRIDE...";
    statusIndicator.style.color = "#ffaa00";

    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text })
        });
        
        const data = await response.json();
        
        if (data.cached) {
            statusIndicator.innerText = "SYSTEM ONLINE";
            statusIndicator.style.color = "#00f3ff";
            appendMessage("JARVIS", data.response, "bot");
            if (data.audio) {
                audioQueue.push(data.audio);
                if (!isPlaying) playNextAudio();
            }
        }
    } catch (err) {
        appendMessage("SYSTEM", "Comms Link Failure.", "bot");
        statusIndicator.innerText = "CONNECTION ERROR";
        statusIndicator.style.color = "red";
    }
}

sendBtn.addEventListener("click", () => sendCommand());
textInput.addEventListener("keypress", (e) => {
    if (e.key === "Enter") sendCommand();
});

// ==========================================
// MÓDULO DE RECONHECIMENTO DE VOZ (WAKE WORD)
// ==========================================
const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

if (SpeechRecognition) {
    const recognition = new SpeechRecognition();
    recognition.continuous = true; // Escuta sem parar
    recognition.interimResults = false;
    recognition.lang = 'pt-BR';

    recognition.onstart = () => {
        micStatus.innerText = "MIC: LISTENING FOR 'JARVIS'...";
        micStatus.style.color = "#00ff88";
    };

    recognition.onresult = (event) => {
        // Pega a última frase dita
        const transcript = event.results[event.results.length - 1][0].transcript.trim().toLowerCase();
        
        // Verifica a Wake Word
        if (transcript.includes("jarvis")) {
            // Recorta o que vem DEPOIS da palavra "jarvis"
            const parts = transcript.split("jarvis");
            const command = parts[parts.length - 1].trim(); // Pega a última parte
            
            if (command.length > 0) {
                // Envia direto pro backend
                sendCommand(command);
            } else {
                // Se só disse "Jarvis", pede a ele para saudar.
                sendCommand("Apenas diga 'Sim, senhor?' ou 'As ordens, senhor'.");
            }
        }
    };

    recognition.onerror = (event) => {
        if (event.error !== 'no-speech') {
            micStatus.innerText = "MIC ERROR: " + event.error;
            micStatus.style.color = "red";
        }
    };

    recognition.onend = () => {
        // Se a engine cair por silêncio prolongado, reinicia na mesma hora
        micStatus.innerText = "MIC: RESTARTING...";
        setTimeout(() => {
            try { recognition.start(); } catch(e){}
        }, 500);
    };

    // Navegadores exigem um clique na tela para ativar o microfone pela 1ª vez
    document.body.addEventListener("click", () => {
        if (micStatus.innerText.includes("CLICK ANYWHERE")) {
            try { recognition.start(); } catch(e){}
            if(audioQueue.length > 0 && !isPlaying) playNextAudio();
        }
    }, { once: true });

} else {
    micStatus.innerText = "MIC NOT SUPPORTED (USE CHROME/EDGE)";
    micStatus.style.color = "red";
}

// Atualiza Hardware a cada 2s
setInterval(async () => {
    try {
        const res = await fetch('/api/status');
        const data = await res.json();
        if (data.cpu !== null) {
            document.getElementById("cpu-stat").innerText = data.cpu.toFixed(1) + "%";
            document.getElementById("cpu-bar").style.width = data.cpu + "%";
            document.getElementById("cpu-bar").style.background = data.cpu > 80 ? "#ff0000" : "#00f3ff";
        }
        if (data.ram !== null) {
            document.getElementById("ram-stat").innerText = data.ram.toFixed(1) + "%";
            document.getElementById("ram-bar").style.width = data.ram + "%";
            document.getElementById("ram-bar").style.background = data.ram > 85 ? "#ff0000" : "#00f3ff";
        }
    } catch (e) {}
}, 2000);
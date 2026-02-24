
// Código para ativar o microfone e escutar 'jarvis'
const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();
recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    if (transcript.includes('jarvis')) {
        // Ação para ativar JARVIS
    }
};
recognition.start();
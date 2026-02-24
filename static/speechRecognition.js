const recognition = new (window.SpeechRecognition || window.webkitSpeechRecognition)();

recognition.onstart = function() {
    console.log('Microfone ativado, escutando...');
};

recognition.onresult = function(event) {
    const transcript = event.results[0][0].transcript;
    console.log('Você disse: ', transcript);
    if (transcript.includes('sua palavra-chave')) {
        console.log('Palavra-chave detectada!');
        // Adicione a ação desejada aqui.
    }
};

recognition.onerror = function(event) {
    console.error('Erro no reconhecimento de fala: ', event.error);
};

recognition.start();
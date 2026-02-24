import speech_recognition as sr

def start_audio_conversation():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print('Aguardando fala...')
        audio = recognizer.listen(source)
        try:
            text = recognizer.recognize_google(audio, language='pt-BR')
            print(f'Você disse: {text}')
        except sr.UnknownValueError:
            print('Não consegui entender o áudio.')
        except sr.RequestError:
            print('Erro ao conectar com o serviço de reconhecimento.')

if __name__ == '__main__':
    start_audio_conversation()
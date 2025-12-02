import sys
import os
from vosk import Model, KaldiRecognizer
import pyaudio

if not os.path.exists("vosk-model-small-es-0.42"):
    print("Descargar modelo de https://alphacephei.com/vosk/models")
    sys.exit(1)

model = Model("vosk-model-small-es-0.42")
recognizer = KaldiRecognizer(model, 16000)

# Start audio stream
mic = pyaudio.PyAudio()
stream = mic.open(format=pyaudio.paInt16, channels=1, rate=16000, input=True, frames_per_buffer=8000)
stream.start_stream()

print("Listening...")

while True:
    data = stream.read(4000)

    diccionario = ["prender"]

    if recognizer.AcceptWaveform(data):
        result = recognizer.Result()  # "INSTRUCCION"
        result = result.replace("{","")
        result = result.replace("}", "")
        result = result.replace("\n", "")
        result = result.replace("\"", "")
        result = result.split(":")[1].strip()
        print(result)

        result = result.split(" ")

        for palabra in result:
            if palabra in diccionario:
                print("accion: " + palabra)

    else:
        pass
        #partial_result = recognizer.PartialResult()
        #print(partial_result)

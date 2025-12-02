import sys
import os
import json
from vosk import Model, KaldiRecognizer
import pyaudio

# --- CONFIGURACIÓN ---

# Comprobar si el modelo de Vosk existe
MODEL_PATH = "vosk-model-small-es-0.42"
if not os.path.exists(MODEL_PATH):
    print(f"El modelo de Vosk no se encuentra en la ruta: {MODEL_PATH}")
    print("Por favor, descárguelo desde https://alphacephei.com/vosk/models y descomprímalo aquí.")
    sys.exit(1)

# Frases clave para controlar el programa
FRASE_ACTIVACION = "jarvis comenzar asistencia"
FRASE_FINALIZAR = "finalizar asistencia"

# Lista de alumnos
alumnos = {
    "jorge garcia": False,
    "andres ruiz": False,
    "juan julian": False,
    "hector leonardo": False,
    "ramon perez": False,
}

# --- ESTADOS DEL PROGRAMA ---
ESTADO_ESPERANDO_COMANDO = "esperando"
ESTADO_TOMANDO_ASISTENCIA = "tomando_asistencia"

# Estado inicial del programa
estado_actual = ESTADO_ESPERANDO_COMANDO

# --- INICIALIZACIÓN DE VOSK Y PYAUDIO ---
model = Model(MODEL_PATH)
lista_palabras = [FRASE_ACTIVACION, FRASE_FINALIZAR] + list(alumnos.keys())
recognizer = KaldiRecognizer(model, 16000, json.dumps(lista_palabras))

mic = pyaudio.PyAudio()
stream = mic.open(format=pyaudio.paInt16,
                  channels=1,
                  rate=16000,
                  input=True,
                  frames_per_buffer=8192)

# --- FUNCIONES AUXILIARES ---

def marcar_asistencia(nombre_reconocido):
    """Busca el nombre en la lista y lo marca como presente."""
    if nombre_reconocido in alumnos:
        if not alumnos[nombre_reconocido]:
            alumnos[nombre_reconocido] = True
            print(f"Asistencia registrada para: {nombre_reconocido.title()}")
        else:
            print(f"{nombre_reconocido.title()} ya tiene asistencia.")
    else:
        print(f"Alumno '{nombre_reconocido}' no encontrado en la lista.")

def imprimir_lista_asistencia():
    """Muestra el resumen final de la asistencia."""
    print("\n--- RESUMEN DE ASISTENCIA ---")
    presentes = [nombre for nombre, presente in alumnos.items() if presente]
    ausentes = [nombre for nombre, presente in alumnos.items() if not presente]

    if presentes:
        print("Presentes:")
        for alumno in presentes:
            print(f"- {alumno.title()}")
    else:
        print("Ningún alumno presente.")

    if ausentes:
        print("\nAusentes:")
        for alumno in ausentes:
            print(f"- {alumno.title()}")
    print("-----------------------------\n")

def reiniciar_asistencia():
    """Reinicia la lista de asistencia para una nueva toma."""
    for alumno in alumnos:
        alumnos[alumno] = False
    print("Lista de asistencia reiniciada.")


# --- BUCLE PRINCIPAL ---
print("Escuchando... Di 'Jarvis, comenzar asistencia' para iniciar.")
try:
    stream.start_stream()
    while True:
        data = stream.read(4096, exception_on_overflow=False)

        if recognizer.AcceptWaveform(data):
            resultado_json = recognizer.Result()
            resultado_dict = json.loads(resultado_json)
            
            texto_reconocido = resultado_dict.get('text', '').strip()

            if texto_reconocido:
                print(f"Texto reconocido: '{texto_reconocido}'")

                # --- LÓGICA DE ESTADOS ---
                if estado_actual == ESTADO_ESPERANDO_COMANDO:
                    if texto_reconocido == FRASE_ACTIVACION:
                        print("\n== MODO ASISTENCIA ACTIVADO ==")
                        print("Di el nombre de un alumno o di 'Finalizar asistencia'.\n")
                        estado_actual = ESTADO_TOMANDO_ASISTENCIA
                
                elif estado_actual == ESTADO_TOMANDO_ASISTENCIA:
                    if texto_reconocido == FRASE_FINALIZAR:
                        print("\n== MODO ASISTENCIA FINALIZADO ==")
                        imprimir_lista_asistencia()
                        reiniciar_asistencia()
                        print("Escuchando... Di 'Jarvis, comenzar asistencia' para iniciar de nuevo.")
                        estado_actual = ESTADO_ESPERANDO_COMANDO
                    else:
                        marcar_asistencia(texto_reconocido)

except KeyboardInterrupt:
    print("\nPrograma interrumpido por el usuario.")
finally:
    print("Cerrando stream de audio...")
    stream.stop_stream()
    stream.close()
    mic.terminate()
    print("Programa finalizado.")
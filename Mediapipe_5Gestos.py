import cv2
import mediapipe as mp
import numpy as np

# --- Inicialización de MediaPipe Hands ---
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# --- Configuración de la Detección de Manos ---
# confidence: Nivel de confianza mínimo para que la detección sea considerada válida.
# max_num_hands: Número máximo de manos a detectar.
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1, # Detectará solo una mano para simplificar
    min_detection_confidence=0.7,
    min_tracking_confidence=0.5)

# --- Función para identificar el gesto ---
def identificar_gesto(hand_landmarks, handedness):
    """
    Identifica el gesto de la mano basado en la posición de sus puntos clave (landmarks).
    """
    # Obtener las coordenadas de los puntos clave
    landmarks = hand_landmarks.landmark
    
    # --- Lógica para Gesto: Palma Abierta (Retroceder) ---
    # Los 5 dedos están extendidos.
    dedos_extendidos = []
    # Pulgar (compara la coordenada x)
    if landmarks[4].x < landmarks[3].x:
        dedos_extendidos.append(1)
    else:
        dedos_extendidos.append(0)
    # Otros 4 dedos (comparan la coordenada y)
    for i, point in enumerate([8, 12, 16, 20]):
        if landmarks[point].y < landmarks[point - 2].y:
            dedos_extendidos.append(1)
        else:
            dedos_extendidos.append(0)
    
    if sum(dedos_extendidos) == 5:
        return "Retroceder"

    # --- Lógica para Gesto: Puño Cerrado (Atrás) ---
    # Ningún dedo, excepto quizás el pulgar, está extendido.
    if sum(dedos_extendidos) == 0:
        return "Atras"

    # --- Lógica para Gesto: Apuntar (Adelante) ---
    # Solo el dedo índice está extendido.
    if dedos_extendidos[1] == 1 and sum(dedos_extendidos) == 1:
        return "Adelante"
        
    # --- Lógica para Gestos: Izquierda y Derecha (con el pulgar) ---
    # Para esto, verificamos la orientación del pulgar y qué mano es.
    mano_detectada = handedness.classification[0].label # 'Left' o 'Right'
    
    # Pulgar extendido y otros dedos cerrados
    if dedos_extendidos[0] == 1 and sum(dedos_extendidos) == 1:
        # Mano derecha apuntando a la izquierda del usuario (DERECHA para la cámara)
        if mano_detectada == 'Right' and landmarks[4].x < landmarks[5].x:
            return "Izquierda"
        # Mano izquierda apuntando a la derecha del usuario (IZQUIERDA para la cámara)
        if mano_detectada == 'Left' and landmarks[4].x > landmarks[5].x:
            return "Derecha"

    return "Gesto no reconocido"


# --- Captura de Video ---
cap = cv2.VideoCapture(0) # 0 para la cámara web por defecto

if not cap.isOpened():
    print("Error: No se puede abrir la cámara.")
    exit()

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        print("Ignorando frame vacío de la cámara.")
        continue

    # Voltear el frame horizontalmente para un efecto espejo
    frame = cv2.flip(frame, 1)
    
    # Convertir la imagen de BGR a RGB
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    
    # Procesar la imagen para detectar manos
    results = hands.process(frame_rgb)
    
    gesto_actual = ""
    
    # Si se detectan manos
    if results.multi_hand_landmarks:
        # Iterar sobre cada mano detectada (aunque configuramos para una sola)
        for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
            # Dibujar los puntos y conexiones en la mano
            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS,
                mp_drawing.DrawingSpec(color=(121, 22, 76), thickness=2, circle_radius=4),
                mp_drawing.DrawingSpec(color=(250, 44, 250), thickness=2, circle_radius=2),
            )
            
            # Identificar el gesto
            gesto_actual = identificar_gesto(hand_landmarks, handedness)

    # --- Mostrar el gesto reconocido en la pantalla ---
    cv2.putText(frame, gesto_actual, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2, cv2.LINE_AA)
    
    # Mostrar el frame resultante
    cv2.imshow('Reconocimiento de Gestos con MediaPipe', frame)
    
    # Salir del bucle si se presiona la tecla 'q'
    if cv2.waitKey(5) & 0xFF == ord('q'):
        break

# --- Liberar recursos ---
cap.release()
cv2.destroyAllWindows()
hands.close()
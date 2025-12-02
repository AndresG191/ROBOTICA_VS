import cv2
import mediapipe as mp
import numpy as np

# Inicializar MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Configurar el modelo de detección de manos
hands = mp_hands.Hands(
    max_num_hands=1,  # Detecta una mano a la vez
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

# Función para clasificar el gesto
def classify_gesture(landmarks):
    # Extraer puntos clave de los dedos (índices basados en MediaPipe)
    thumb_tip = landmarks[4]  # Punta del pulgar
    index_tip = landmarks[8]  # Punta del índice
    middle_tip = landmarks[12]  # Punta del medio
    ring_tip = landmarks[16]  # Punta del anular
    pinky_tip = landmarks[20]  # Punta del meñique

    # Calcular si los dedos están abiertos o cerrados (comparando con la base de la palma)
    wrist = landmarks[0]  # Base de la palma
    thumb_open = thumb_tip.y < wrist.y  # Pulgar arriba si está abierto
    fingers_open = [
        index_tip.y < wrist.y,
        middle_tip.y < wrist.y,
        ring_tip.y < wrist.y,
        pinky_tip.y < wrist.y
    ]
    num_fingers_open = sum(1 for open in fingers_open if open)

    # Clasificación básica de gestos
    if not thumb_open and not any(fingers_open):  # Todos los dedos cerrados
        return "piedra"
    elif thumb_open and num_fingers_open == 4:  # Todos los dedos abiertos
        return "papel"
    elif thumb_open and num_fingers_open == 1:  # Solo índice abierto
        return "tijera"
    else:
        return "desconocido"

# Inicializar la captura de video
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: No se pudo abrir la cámara.")
    exit()

# Bucle principal
while cap.isOpened():
    success, image = cap.read()
    if not success:
        print("Error: No se pudo leer el frame.")
        break

    # Convertir la imagen a RGB
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = hands.process(image_rgb)

    # Dibujar las detecciones
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(
                image, hand_landmarks, mp_hands.HAND_CONNECTIONS
            )
            # Clasificar el gesto
            gesture = classify_gesture(hand_landmarks.landmark)
            cv2.putText(image, f"Gesto: {gesture}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    # Mostrar la imagen
    cv2.imshow('Detección de Manos - Piedra, Papel, Tijera', image)

    # Salir con 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Liberar recursos
cap.release()
cv2.destroyAllWindows()
import turtle
import math
import sys

# --- 1. CONFIGURACIÓN INICIAL Y COLORES ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800

# Colores (ajustados para Turtle)
BACKGROUND_COLOR = "dark slate gray" # Un color oscuro para el fondo
TRACK_COLOR = "light sky blue"       # Color claro de la pista
CAR_COLOR = "red"
FINISH_COLOR = "white"

# --- 2. DIBUJO DEL CIRCUITO (Turtle Graphics) ---

def draw_track(t):
    """
    Dibuja el circuito de carreras usando la tortuga 't'
    mediante comandos de relleno y líneas suaves (grosor de pluma).
    """
    # 1. Configuración de la tortuga para el dibujo del mapa
    t.speed(0)          # Velocidad máxima de dibujo
    t.hideturtle()      # Ocultar la tortuga de dibujo
    t.pensize(80)       # Grosor de la pluma para simular el ancho de la pista
    t.color(TRACK_COLOR)
    
    # 2. Puntos de control aproximados del circuito (basados en un plano de 800x800)
    # Las coordenadas de Turtle van de -400 a 400.
    
    # Mover al punto de inicio sin dibujar
    t.penup()
    t.goto(300, -300) # Cerca de la línea de meta
    t.pendown()

    # Iniciar el dibujo del trazo (usando un grosor de 80)
    
    # Segmento de subida hacia la derecha
    t.goto(350, -250)
    t.goto(350, 150)
    
    # Gran curva superior derecha
    t.circle(-200, 90) # Curva a la izquierda con radio 200 por 90 grados
    
    # Tramo superior
    t.goto(-100, 350)
    
    # Curva superior izquierda
    t.circle(-100, 90) 
    
    # Tramo de bajada
    t.goto(-200, 150)
    
    # Inicio de la "M" (serpentina)
    t.goto(-100, 0)
    t.goto(100, -100)
    t.goto(-100, -200)
    t.goto(100, -300) 
    
    # Curva inferior izquierda
    t.goto(0, -350)
    t.circle(100, 90)
    
    # Tramo final y curva hacia la meta
    t.goto(250, -250) 
    t.goto(300, -300) # Conecta con el inicio de la meta

    # Línea de meta (Checkered Flag)
    t.penup()
    t.goto(290, -300)
    t.color(FINISH_COLOR) 
    t.pensize(15) 
    t.right(90)
    t.pendown()
    
    # Dibuja la línea de meta (un segmento blanco)
    t.forward(50) 
    t.left(90)
    t.pensize(1)
    
    # Volver a penup
    t.penup()

# --- 3. CLASE DEL JUGADOR/COCHE ---

class Car(turtle.Turtle):
    """Tortuga que representa el coche, controlada por el usuario."""
    def __init__(self, start_pos, screen):
        super().__init__()
        self.screen = screen
        self.shape("square") # Forma simple para el coche
        self.color(CAR_COLOR)
        self.penup()
        self.goto(start_pos)
        self.setheading(90) # Inicialmente orientado hacia adelante
        self.speed_val = 0
        self.max_speed = 5
        self.acceleration = 0.5
        self.rotation_speed = 10

    def accelerate(self):
        self.speed_val = min(self.max_speed, self.speed_val + self.acceleration)

    def brake(self):
        self.speed_val = max(-self.max_speed / 2, self.speed_val - self.acceleration)

    def turn_left(self):
        self.left(self.rotation_speed)

    def turn_right(self):
        self.right(self.rotation_speed)
        
    def move(self):
        """Mueve el coche basado en la velocidad y el heading."""
        self.forward(self.speed_val)
        
        # Aplicar fricción para detenerse si no se presiona nada
        if abs(self.speed_val) > 0.1:
            self.speed_val *= 0.95 
        else:
            self.speed_val = 0

# --- 4. FUNCIÓN PRINCIPAL Y BUCLE DEL JUEGO ---

def main():
    # 1. Configuración de la Ventana
    screen = turtle.Screen()
    screen.setup(SCREEN_WIDTH, SCREEN_HEIGHT)
    screen.title("Simulador de Carreras 2D (Turtle)")
    screen.bgcolor(BACKGROUND_COLOR)
    screen.tracer(0) # Desactiva el dibujado automático para un movimiento más suave

    # 2. Dibujar el Mapa Fijo
    map_drawer = turtle.Turtle()
    draw_track(map_drawer)
    
    # 3. Inicializar el Coche
    start_point = (300, -300)
    car = Car(start_point, screen)
    
    # 4. Controles del Jugador
    screen.listen()
    screen.onkeypress(car.accelerate, "Up")
    screen.onkeypress(car.brake, "Down")
    screen.onkeypress(car.turn_left, "Left")
    screen.onkeypress(car.turn_right, "Right")

    # 5. Bucle Principal
    running = True
    while running:
        car.move()
        
        # Actualiza la pantalla después de mover la tortuga
        screen.update()

    screen.mainloop()

if __name__ == '__main__':
    main()

import pygame
import random
import sys

# --- 1. Configuración de Pygame y del Laberinto ---
CELL_SIZE = 30  # Tamaño de cada celda en píxeles
N = 21          # Dimensión del laberinto (N x N), debe ser impar
WIDTH = N * CELL_SIZE
HEIGHT = N * CELL_SIZE

# Colores
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)   # Color de 'A' (Inicio)
RED = (255, 0, 0)     # Color del Jugador
BLUE = (0, 0, 255)    # Color de 'B' (Final)
MAGENTA = (255, 0, 255) # Color de la Salida Falsa ('X') - Alto Contraste

# --- 2. Algoritmo de Generación DFS ---

def inicializar_laberinto(n):
    """0=Camino, 1=Pared, 2=Inicio (A), 3=Final (B), 4=Salida Falsa"""
    return [[1] * n for _ in range(n)]

def generar_laberinto_dfs(laberinto, x, y, n):
    """Generación recursiva de caminos usando DFS."""
    direcciones = [(0, 2), (0, -2), (2, 0), (-2, 0)]
    random.shuffle(direcciones)
    
    for dx, dy in direcciones:
        nx, ny = x + dx, y + dy
        
        # Validación de límites
        if 0 <= nx < n and 0 <= ny < n:
            if laberinto[ny][nx] == 1:
                # Romper pared intermedia
                wall_x, wall_y = x + dx // 2, y + dy // 2
                laberinto[wall_y][wall_x] = 0
                
                # Crear nuevo camino
                laberinto[ny][nx] = 0
                
                generar_laberinto_dfs(laberinto, nx, ny, n)

def colocar_elementos(laberinto, n):
    """
    Coloca A, B, y Salidas Falsas ('X'=4) garantizando el muestreo
    de puntos que son caminos.
    """
    caminos = []
    bordes_camino = [] 

    for r in range(n):
        for c in range(n):
            if laberinto[r][c] == 0:
                caminos.append((c, r)) # (x, y)
                # Almacenar caminos que estén en el borde
                if r == 0 or r == n - 1 or c == 0 or c == n - 1:
                    bordes_camino.append((c, r))

    # 1. COLOCAR 'A' (Inicio) y 'B' (Final)
    
    # Intentar usar los bordes para A y B
    if len(bordes_camino) >= 2:
        inicio_pos, final_pos = random.sample(bordes_camino, 2)
    else:
        # Fallback si no hay suficientes bordes
        inicio_pos, final_pos = random.sample(caminos, 2)
        
    laberinto[inicio_pos[1]][inicio_pos[0]] = 2  # 'A' (Inicio)
    laberinto[final_pos[1]][final_pos[0]] = 3    # 'B' (Final)
    
    # Eliminar A y B de la lista de caminos disponibles para las salidas falsas
    caminos_libres = [p for p in caminos if p != inicio_pos and p != final_pos]
    
    # 2. COLOCAR SALIDAS FALSAS ('X' = 4)
    
    # Número de salidas falsas a garantizar (mínimo 3)
    num_falsas = max(3, n // 7) 
    
    # Muestrear solo de caminos_libres para evitar errores de índice y garantizar que son caminos
    num_a_seleccionar = min(len(caminos_libres), num_falsas)
    
    if num_a_seleccionar > 0:
        posiciones_falsas = random.sample(caminos_libres, num_a_seleccionar)
        for x, y in posiciones_falsas:
            # Marcamos la celda como Salida Falsa (4)
            laberinto[y][x] = 4 
            
    return inicio_pos

# --- 3. Lógica del Jugador y Juego ---

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.color = RED
        self.rect = pygame.Rect(x * CELL_SIZE + 5, y * CELL_SIZE + 5, CELL_SIZE - 10, CELL_SIZE - 10)

    def draw(self, screen):
        # Dibuja al jugador como un círculo rojo
        pygame.draw.circle(screen, self.color, (self.rect.centerx, self.rect.centery), CELL_SIZE // 3)

    def move(self, dx, dy, maze_map):
        """Intenta mover al jugador y verifica colisiones y victoria."""
        new_x = self.x + dx
        new_y = self.y + dy

        # Chequeo de límites y colisiones (1 = Pared)
        if 0 <= new_x < N and 0 <= new_y < N:
            if maze_map[new_y][new_x] != 1:
                # Movimiento exitoso
                self.x = new_x
                self.y = new_y
                self.rect.x = new_x * CELL_SIZE + 5
                self.rect.y = new_y * CELL_SIZE + 5
                
                # Chequeo de victoria (3 = Final B)
                if maze_map[self.y][self.x] == 3:
                    return True 
        return False

# --- 4. Función de Dibujo (Clave para la Visibilidad) ---

def dibujar_escena(screen, maze_map):
    """Dibuja el laberinto, el inicio, el final y las salidas falsas."""
    for y in range(N):
        for x in range(N):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            
            # Dibujar Paredes (██)
            if maze_map[y][x] == 1:
                pygame.draw.rect(screen, BLACK, rect)
            
            # Dibujar Inicio 'A' (Borde Verde)
            elif maze_map[y][x] == 2:
                pygame.draw.rect(screen, GREEN, rect, 3) 
            
            # Dibujar Final 'B' (Borde Azul)
            elif maze_map[y][x] == 3:
                pygame.draw.rect(screen, BLUE, rect, 3) 
            
            # DIBUJAR SALIDA FALSA 'X' (CUADRADO MAGENTA SÓLIDO)
            elif maze_map[y][x] == 4:
                pygame.draw.rect(screen, MAGENTA, rect) # Cuadrado sólido MAGENTA

# --- 5. Función Principal (Game Loop) ---

def main():
    #random.seed(34)
    pygame.init()
    
    global N, WIDTH, HEIGHT
    if N % 2 == 0:
        N += 1
        WIDTH = N * CELL_SIZE
        HEIGHT = N * CELL_SIZE
        
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"Laberinto Procedural {N}x{N}")
    clock = pygame.time.Clock()
    
    # Generar el laberinto y obtener la posición de inicio
    maze_map = inicializar_laberinto(N)
    maze_map[1][1] = 0
    generar_laberinto_dfs(maze_map, 1, 1, N)
    inicio_pos = colocar_elementos(maze_map, N)
    
    # Inicializar jugador
    player = Player(inicio_pos[0], inicio_pos[1])
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                dx, dy = 0, 0
                if event.key == pygame.K_UP:
                    dy = -1
                elif event.key == pygame.K_DOWN:
                    dy = 1
                elif event.key == pygame.K_LEFT:
                    dx = -1
                elif event.key == pygame.K_RIGHT:
                    dx = 1
                
                # Intentar mover y verificar si ha ganado
                if player.move(dx, dy, maze_map):
                    print("¡Felicidades! Encontraste la salida (B).")
                    running = False 

        # --- Dibujo ---
        screen.fill(WHITE)
        dibujar_escena(screen, maze_map)
        player.draw(screen)
        
        pygame.display.flip()
        clock.tick(10)

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()
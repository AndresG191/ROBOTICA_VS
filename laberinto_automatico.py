import pygame
import random
import sys
import time
import collections

# --- 1. Configuración Global ---
CELL_SIZE = 30  # Tamaño de cada celda en píxeles
N = 21          # Dimensión del laberinto (N x N), debe ser impar
WIDTH = N * CELL_SIZE
HEIGHT = N * CELL_SIZE

# Colores
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)     # Color de 'A' (Inicio)
RED = (255, 0, 0)       # Color del Jugador
BLUE = (0, 0, 255)      # Color de 'B' (Final)
MAGENTA = (255, 0, 255) # Color de la Salida Falsa ('X')
SOLVER_COLOR = (255, 165, 0) # Naranja para la ruta resuelta

# --- 2. Algoritmo de Generación DFS ---

def inicializar_laberinto(n):
    """Inicializa la matriz N x N. 0=Camino, 1=Pared, 2='A', 3='B', 4='X'"""
    return [[1] * n for _ in range(n)]

def generar_laberinto_dfs(laberinto, x, y, n):
    """Generación recursiva de caminos usando DFS."""
    direcciones = [(0, 2), (0, -2), (2, 0), (-2, 0)]
    random.shuffle(direcciones)
    
    for dx, dy in direcciones:
        nx, ny = x + dx, y + dy
        
        if 0 <= nx < n and 0 <= ny < n:
            if laberinto[ny][nx] == 1:
                # Romper pared intermedia
                wall_x, wall_y = x + dx // 2, y + dy // 2
                laberinto[wall_y][wall_x] = 0
                
                # Crear nuevo camino
                laberinto[ny][nx] = 0
                
                generar_laberinto_dfs(laberinto, nx, ny, n)

def colocar_elementos(laberinto, n):
    """Coloca 'A', 'B' y las Salidas Falsas ('X'=4)."""
    caminos = []
    bordes_camino = [] 

    for r in range(n):
        for c in range(n):
            if laberinto[r][c] == 0:
                caminos.append((c, r)) 
                if r == 0 or r == n - 1 or c == 0 or c == n - 1:
                    bordes_camino.append((c, r))

    # 1. COLOCAR 'A' (Inicio) y 'B' (Final)
    if len(bordes_camino) >= 2:
        inicio_pos, final_pos = random.sample(bordes_camino, 2)
    else:
        inicio_pos, final_pos = random.sample(caminos, 2)
        
    laberinto[inicio_pos[1]][inicio_pos[0]] = 2
    laberinto[final_pos[1]][final_pos[0]] = 3
    
    caminos_libres = [p for p in caminos if p != inicio_pos and p != final_pos]
    
    # 2. COLOCAR SALIDAS FALSAS ('X' = 4)
    num_falsas = max(3, n // 7) 
    num_a_seleccionar = min(len(caminos_libres), num_falsas)
    
    if num_a_seleccionar > 0:
        posiciones_falsas = random.sample(caminos_libres, num_a_seleccionar)
        for x, y in posiciones_falsas:
            laberinto[y][x] = 4 
            
    # Devuelve ambas posiciones para que el solver las use
    return inicio_pos, final_pos 

# --- 3. Solucionador (BFS) ---

def solve_maze_bfs(maze_map, start_pos, end_val=3):
    """Encuentra la ruta más corta usando BFS."""
    N = len(maze_map)
    start_x, start_y = start_pos
    
    queue = collections.deque([(start_x, start_y, [])])
    visited = set([(start_x, start_y)]) 
    
    directions = {
        (0, -1): pygame.K_UP,     # ARRIBA
        (0, 1): pygame.K_DOWN,    # ABAJO
        (-1, 0): pygame.K_LEFT,   # IZQUIERDA
        (1, 0): pygame.K_RIGHT    # DERECHA
    }
    
    while queue:
        x, y, path = queue.popleft()

        if maze_map[y][x] == end_val:
            return path 

        for (dx, dy), key_code in directions.items():
            nx, ny = x + dx, y + dy

            if 0 <= nx < N and 0 <= ny < N:
                if maze_map[ny][nx] != 1 and (nx, ny) not in visited:
                    visited.add((nx, ny))
                    new_path = path + [key_code]
                    queue.append((nx, ny, new_path))
                    
    return None 

# --- 4. Lógica del Jugador y Dibujo ---

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.color = RED

    def draw(self, screen):
        # Dibuja al jugador como un círculo rojo
        center_x = self.x * CELL_SIZE + CELL_SIZE // 2
        center_y = self.y * CELL_SIZE + CELL_SIZE // 2
        pygame.draw.circle(screen, self.color, (center_x, center_y), CELL_SIZE // 3)

    def move(self, dx, dy, maze_map):
        new_x = self.x + dx
        new_y = self.y + dy

        if 0 <= new_x < N and 0 <= new_y < N:
            if maze_map[new_y][new_x] != 1: # Si no es pared
                self.x = new_x
                self.y = new_y
                
                if maze_map[self.y][self.x] == 3: # Si es la meta 'B'
                    return True 
        return False

def dibujar_escena(screen, maze_map, solved_coords=None):
    """Dibuja el laberinto, con opción de dibujar el camino de la solución."""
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
                pygame.draw.rect(screen, MAGENTA, rect)
                
            # Dibujar el camino resuelto (pequeño círculo naranja)
            if solved_coords and (x, y) in solved_coords:
                center_x = x * CELL_SIZE + CELL_SIZE // 2
                center_y = y * CELL_SIZE + CELL_SIZE // 2
                pygame.draw.circle(screen, SOLVER_COLOR, (center_x, center_y), CELL_SIZE // 6)


# --- 5. Función Principal (Game Loop con Solución Automática) ---

def main():
    # El laberinto será ALEATORIO en cada ejecución porque no hay random.seed()
    
    pygame.init()
    
    global N, WIDTH, HEIGHT
    if N % 2 == 0:
        N += 1
        WIDTH = N * CELL_SIZE
        HEIGHT = N * CELL_SIZE
        
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"Laberinto Automático Aleatorio {N}x{N} (BFS Solver)")
    clock = pygame.time.Clock()
    
    # Generar el laberinto y obtener posiciones
    maze_map = inicializar_laberinto(N)
    maze_map[1][1] = 0
    generar_laberinto_dfs(maze_map, 1, 1, N)
    inicio_pos, final_pos = colocar_elementos(maze_map, N)
    
    # Inicializar jugador y solucionar
    player = Player(inicio_pos[0], inicio_pos[1])
    solution_path = solve_maze_bfs(maze_map, inicio_pos)
    
    solver_active = False
    move_index = 0
    solved_coords = []

    if solution_path:
        print(f"Solución encontrada. Longitud: {len(solution_path)} movimientos.")
        solver_active = True
        
        # Mapear la ruta para el dibujo (coordenadas x, y)
        key_to_move = {
            pygame.K_UP: (0, -1),
            pygame.K_DOWN: (0, 1),
            pygame.K_LEFT: (-1, 0),
            pygame.K_RIGHT: (1, 0)
        }
        
        temp_x, temp_y = inicio_pos
        solved_coords.append(inicio_pos)
        
        for move_key in solution_path:
            dx, dy = key_to_move[move_key]
            temp_x += dx
            temp_y += dy
            solved_coords.append((temp_x, temp_y))
    else:
        print("¡ADVERTENCIA! No se encontró ninguna solución.")


    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        # --- MOVIMIENTO AUTOMÁTICO (ACTIVADO POR EL SOLVER) ---
        if solver_active and move_index < len(solution_path):
            
            # Control de velocidad (mueve una celda cada 0.08 segundos)
            time.sleep(0.08) 
            
            move_key = solution_path[move_index]
            
            # Mapear el código de tecla a dx, dy
            dx, dy = 0, 0
            if move_key == pygame.K_UP: dy = -1
            elif move_key == pygame.K_DOWN: dy = 1
            elif move_key == pygame.K_LEFT: dx = -1
            elif move_key == pygame.K_RIGHT: dx = 1
            
            # Mover al jugador
            if player.move(dx, dy, maze_map):
                print("¡Solución automática concluida!")
                solver_active = False # Detiene el movimiento al llegar
                
            move_index += 1
        
        elif solver_active and move_index >= len(solution_path):
            solver_active = False
            
        # --- Dibujo ---
        screen.fill(WHITE)
        dibujar_escena(screen, maze_map, solved_coords) 
        player.draw(screen)
        
        pygame.display.flip()
        clock.tick(60) # Mantiene el framerate del juego

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()

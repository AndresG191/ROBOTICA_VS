import pygame
import random
import sys
import time
import collections
import heapq 

# --- 1. Configuración Global ---
CELL_SIZE = 30  
N = 21          
WIDTH = N * CELL_SIZE
HEIGHT = N * CELL_SIZE

# --- ALMACENAMIENTO GLOBAL para Pesos Fijos (NECESARIO) ---
_cost_map_cache = None 
_metas_cache = None
# ---

# Colores y Metas (A a J)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
META_COLORS = [
    (0, 200, 0), (0, 0, 255), (255, 165, 0), (128, 0, 128), 
    (0, 128, 128), (255, 192, 203), (100, 100, 100), (139, 69, 19), 
    (255, 215, 0), (255, 0, 0) # J (Índice 9)
]
MAGENTA = (255, 0, 255) 
RED = (255, 0, 0) 
SOLVER_COLOR = (255, 255, 255) 
# ---

# --- 2. Algoritmo de Generación DFS (Funciones Generales) ---

def inicializar_laberinto(n):
    """Inicializa la matriz N x N. 0=Camino, 1=Pared, Valores >= 2 son Metas."""
    return [[1] * n for _ in range(n)]

def generar_laberinto_dfs(laberinto, x, y, n):
    direcciones = [(0, 2), (0, -2), (2, 0), (-2, 0)]
    random.shuffle(direcciones)
    
    for dx, dy in direcciones:
        nx, ny = x + dx, y + dy
        
        if 0 <= nx < n and 0 <= ny < n:
            if laberinto[ny][nx] == 1:
                wall_x, wall_y = x + dx // 2, y + dy // 2
                laberinto[wall_y][wall_x] = 0
                laberinto[ny][nx] = 0
                generar_laberinto_dfs(laberinto, nx, ny, n)

def colocar_elementos(laberinto, n):
    """
    Coloca Múltiples Metas (A, B, C... hasta J) y Salidas Falsas.
    Utiliza el caché para mantener las metas fijas en ejecuciones subsiguientes.
    """
    global _metas_cache
    
    # 1. Usar Caché si existe
    if _metas_cache is not None:
        metas = _metas_cache.copy()
        # Restaurar los valores en el laberinto
        for name, (x, y, val) in metas.items():
             laberinto[y][x] = val
        return metas

    # 2. Generación (Solo la primera vez)
    caminos = [(c, r) for r in range(n) for c in range(n) if laberinto[r][c] == 0]
    
    num_metas = 10 # Forzado A (2) a J (11)
    
    if len(caminos) < num_metas:
        metas_pos = random.sample(caminos, len(caminos))
    else:
        metas_pos = random.sample(caminos, num_metas)
    
    metas = {} 
    
    for i in range(len(metas_pos)):
        x, y = metas_pos[i]
        meta_value = i + 2 
        meta_name = chr(ord('A') + i)
        
        laberinto[y][x] = meta_value
        metas[meta_name] = (x, y, meta_value)

    caminos_libres = [p for p in caminos if laberinto[p[1]][p[0]] == 0]
    if len(caminos_libres) > 0:
        posiciones_falsas = random.sample(caminos_libres, min(len(caminos_libres), max(3, n // 7)))
        for x, y in posiciones_falsas:
            laberinto[y][x] = 100 
            
    _metas_cache = metas
    return metas

def generar_costos(laberinto, n):
    """
    Asigna un costo aleatorio a cada celda de camino (0) o meta, 
    y lo cachea para mantener los pesos fijos.
    """
    global _cost_map_cache # <<<< CORRECCIÓN APLICADA AQUÍ
    
    # 1. Usar Caché si existe
    if _cost_map_cache is not None:
        return _cost_map_cache
    
    # 2. Generación (Solo la primera vez)
    cost_map = [[0] * n for _ in range(n)]
    for y in range(n):
        for x in range(n):
            if laberinto[y][x] == 0 or laberinto[y][x] >= 2:
                cost_map[y][x] = random.randint(1, 5)
            else:
                cost_map[y][x] = float('inf') 
                
    _cost_map_cache = cost_map
    return cost_map

def solve_weighted_maze(maze_map, cost_map, start_pos, end_pos, min_dist_path):
    """Encuentra la ruta de menor costo usando Dijkstra modificado con Branch and Bound."""
    N = len(maze_map)
    start_x, start_y = start_pos
    end_x, end_y = end_pos
    
    priority_queue = [(0, start_x, start_y, [])]
    min_cost = {(start_x, start_y): 0}
    
    # La distancia mínima global es el costo de la mejor ruta encontrada hasta ahora
    min_global_cost = min_dist_path.get(end_pos, float('inf')) 
    
    directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
    
    while priority_queue:
        cost, x, y, path = heapq.heappop(priority_queue)

        # 1. PRUNING (Branch and Bound)
        if cost >= min_global_cost:
            continue
            
        # Condición de Victoria
        if (x, y) == (end_x, end_y):
            if cost < min_global_cost:
                min_dist_path[end_pos] = cost 
                return path 
            
        # Explorar vecinos
        for dx, dy in directions:
            nx, ny = x + dx, y + dy

            if 0 <= nx < N and 0 <= ny < N and maze_map[ny][nx] != 1 and maze_map[ny][nx] != 100:
                
                step_cost = cost_map[ny][nx]
                new_cost = cost + step_cost
                
                # 2. OPTIMIZACIÓN DE DIJKSTRA
                if new_cost < min_cost.get((nx, ny), float('inf')):
                    
                    min_cost[(nx, ny)] = new_cost
                    new_path = path + [(dx, dy)] 
                    heapq.heappush(priority_queue, (new_cost, nx, ny, new_path))
                    
    return None

# --- 5. Lógica del Jugador y Dibujo ---

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.color = RED 

    def draw(self, screen):
        center_x = self.x * CELL_SIZE + CELL_SIZE // 2
        center_y = self.y * CELL_SIZE + CELL_SIZE // 2
        pygame.draw.circle(screen, self.color, (center_x, center_y), CELL_SIZE // 3)

    def move(self, dx, dy, maze_map):
        new_x = self.x + dx
        new_y = self.y + dy

        if 0 <= new_x < N and 0 <= new_y < N:
            if maze_map[new_y][new_x] != 1: 
                self.x = new_x
                self.y = new_y
                
                if maze_map[self.y][self.x] >= 2: 
                    return maze_map[self.y][self.x]
        return 0

def dibujar_escena(screen, maze_map, cost_map, metas, solved_coords=None):
    font = pygame.font.Font(None, 18)
    
    for y in range(N):
        for x in range(N):
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            
            if maze_map[y][x] == 1:
                pygame.draw.rect(screen, BLACK, rect)
            
            else:
                if solved_coords and (x, y) in solved_coords:
                    pygame.draw.rect(screen, (200, 200, 255), rect)
                else:
                    pygame.draw.rect(screen, WHITE, rect)
                
                costo = cost_map[y][x]
                text_surface = font.render(str(costo), True, (50, 50, 50))
                screen.blit(text_surface, (x * CELL_SIZE + 2, y * CELL_SIZE + 2))
                
                if maze_map[y][x] >= 2 and maze_map[y][x] <= len(META_COLORS) + 1:
                    meta_index = maze_map[y][x] - 2
                    color = META_COLORS[meta_index]
                    
                    pygame.draw.rect(screen, color, rect, 3) 
                    
                    meta_name = chr(ord('A') + meta_index)
                    text_meta = font.render(meta_name, True, color)
                    screen.blit(text_meta, (x * CELL_SIZE + CELL_SIZE // 2 - 5, y * CELL_SIZE + CELL_SIZE // 2 - 5))
                
                elif maze_map[y][x] == 100:
                    pygame.draw.rect(screen, MAGENTA, rect)


# --- 6. Función Principal (Game Loop con Solución Automática) ---

def main():
    # Establecer la semilla aquí si quieres que la GENERACIÓN DE CAMINOS sea fija.
    # Si quieres que todo (caminos, metas y costos) sea aleatorio, comenta esta línea.
    # random.seed(34) 
    
    pygame.init()
    pygame.font.init()

    global N, WIDTH, HEIGHT
    
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"Laberinto Ponderado A->J ({N}x{N})")
    clock = pygame.time.Clock()
    
    # Generación
    maze_map = inicializar_laberinto(N)
    maze_map[1][1] = 0
    generar_laberinto_dfs(maze_map, 1, 1, N)
    
    metas = colocar_elementos(maze_map, N)
    cost_map = generar_costos(maze_map, N)
    
    # --- Configuración del Sistema de Metas (A->B->C...->J) ---
    metas_ordenadas = sorted(metas.values(), key=lambda item: item[2])
    
    if len(metas_ordenadas) < 10:
        print(f"ADVERTENCIA: Solo se encontraron {len(metas_ordenadas)} metas. La ruta no llegará a J.")
        
    rutas_a_resolver = []
    
    # El bucle va hasta len(metas_ordenadas) - 1 para encadenar A->B, B->C, etc.
    for i in range(len(metas_ordenadas) - 1):
        rutas_a_resolver.append((metas_ordenadas[i], metas_ordenadas[i+1]))

    if not rutas_a_resolver:
        print("Error: Se necesita al menos una meta final para iniciar la ruta.")
        pygame.quit()
        sys.exit()

    # --- Solución de Ruta Total (Branch and Bound / Dijkstra) ---
    ruta_total = []
    coordenadas_totales = []
    min_dist_path_segments = {} 
    
    current_pos = metas_ordenadas[0][0], metas_ordenadas[0][1] # Posición de A
    
    for start_meta, end_meta in rutas_a_resolver:
        start_pos_segment = current_pos 
        end_pos_segment = end_meta[0], end_meta[1]
        
        start_char = chr(start_meta[2] - 2 + ord('A'))
        end_char = chr(end_meta[2] - 2 + ord('A'))
        
        print(f"Buscando ruta ponderada de {start_char} a {end_char}...")
        
        segmento_ruta = solve_weighted_maze(maze_map, cost_map, start_pos_segment, end_pos_segment, min_dist_path_segments)
        
        if segmento_ruta is None:
            print(f"¡Error! No se pudo encontrar la ruta de {start_char} a {end_char}. Terminando.")
            ruta_total = []
            break 

        ruta_total.extend(segmento_ruta)
        current_pos = end_pos_segment 
        
    # Mapear las coordenadas totales para el dibujo
    if ruta_total:
        temp_x, temp_y = metas_ordenadas[0][0], metas_ordenadas[0][1]
        coordenadas_totales.append((temp_x, temp_y)) 
        
        for dx, dy in ruta_total:
            temp_x += dx
            temp_y += dy
            coordenadas_totales.append((temp_x, temp_y))

        total_cost = sum(cost_map[y][x] for x, y in coordenadas_totales)
        print(f"Ruta completa (A -> ... -> J) resuelta. Costo total: {total_cost}.")
    

    # Inicializar jugador
    player = Player(metas_ordenadas[0][0], metas_ordenadas[0][1])
    solver_active = True
    move_index = 0
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        # --- MOVIMIENTO AUTOMÁTICO ---
        if solver_active and move_index < len(ruta_total):
            
            time.sleep(0.08) 
            
            dx, dy = ruta_total[move_index]
            
            player.move(dx, dy, maze_map)
            move_index += 1
        
        elif solver_active and move_index >= len(ruta_total):
            solver_active = False 
            print("¡Todas las rutas ponderadas han sido completadas!")
            
        # --- Dibujo ---
        screen.fill(WHITE)
        dibujar_escena(screen, maze_map, cost_map, metas, coordenadas_totales) 
        player.draw(screen)
        
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == '__main__':
    main()

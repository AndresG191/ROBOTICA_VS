from collections import deque
import random

class Grafoponderado:
    def __init__(self):
        self.nodos = {}

    def agregar_nodo(self, nombre_nodo):
        if nombre_nodo not in self.nodos:
            self.nodos[nombre_nodo] = {}

    def agregar_arista(self, nodo_origen, nodo_destino, peso, bidireccional = True):
        self.agregar_nodo(nodo_origen)
        self.agregar_nodo(nodo_destino)     

        self.nodos[nodo_origen][nodo_destino] = peso

        if bidireccional:
            self.nodos[nodo_destino][nodo_origen] = peso

    def mostrar_grafo(self):
        print("---- Estructura Grafo Ponderado ----")
        for nodo, conexiones in self.nodos.items():
            print(f" Nodo {nodo}:")
            if not conexiones:
                print(" -Sin conexiones")
            for vecino, peso in conexiones.items():
                print(f"    ->Conectado con {vecino} (Peso: {peso})")

    def encontrar_ruta_bfs(self, inicio, fin):
        if inicio not in self.nodos or fin not in self.nodos:
            return None
        
        cola = deque([[inicio]])
        visitados = {inicio}

        while cola:
            ruta_actual = cola.popleft()
            nodo_actual = ruta_actual[-1]

            #Si el nodo actual es el destino, se encuentra la ruta.
            if nodo_actual == fin:
                return ruta_actual
            
            for vecino in self.nodos[nodo_actual]:
                if vecino not in visitados:
                    nueva_ruta = list(ruta_actual)
                    nueva_ruta.append(vecino)

                    cola.append(nueva_ruta)
                    visitados.add(vecino)

        return None
    
    # --- PEGA EL MÉTODO QUE FALTA JUSTO AQUÍ ---
    def calcular_peso_ruta(self, ruta):
        """
        Calcula el peso total de una ruta específica (una lista de nodos).
        """
        peso_total = 0
        # Iteramos desde el primer nodo hasta el penúltimo
        for i in range(len(ruta) - 1):
            nodo_actual = ruta[i]
            siguiente_nodo = ruta[i+1]
            
            # Verificamos si la conexión existe en el grafo
            if siguiente_nodo in self.nodos[nodo_actual]:
                peso_total += self.nodos[nodo_actual][siguiente_nodo]
            else:
                # Si un tramo de la ruta no existe, la ruta es inválida
                return float('infinity')
                
        return peso_total

    # (Este método va DENTRO de la clase Grafoponderado)
    def generar_ruta_aleatoria(self, inicio, fin):
        """
        Genera una "solución" creando una ruta aleatoria desde un nodo de inicio
        a uno de fin. No garantiza que la ruta sea óptima.
        """
        if inicio not in self.nodos or fin not in self.nodos:
            return None # Nodos no existen

        ruta = [inicio]
        nodo_actual = inicio
        
        # Límite de pasos para evitar bucles infinitos en grafos complejos
        max_pasos = len(self.nodos) * 2 
        pasos_dados = 0

        # Continúa hasta llegar al fin o exceder los pasos
        while nodo_actual != fin and pasos_dados < max_pasos:
            vecinos = list(self.nodos[nodo_actual].keys())
            
            # Si el nodo no tiene vecinos (callejón sin salida), la ruta falla
            if not vecinos:
                return None
            
            # Elige un vecino al azar para el siguiente paso
            siguiente_nodo = random.choice(vecinos)
            ruta.append(siguiente_nodo)
            nodo_actual = siguiente_nodo
            pasos_dados += 1
        
        # Devuelve la ruta solo si realmente llegó al destino
        if ruta[-1] == fin:
            return ruta
        else:
            return None # No se pudo encontrar una ruta en los pasos permitidos

    # (Este método va DENTRO de la clase Grafoponderado)
    def obtener_solucion_vecina(self, ruta):
        """
        Toma una ruta existente y genera una "solución vecina" modificándola.
        Escoge un nodo intermedio al azar y lo sustituye por un vecino,
        siempre que la nueva ruta sea válida.
        """
        # Si la ruta es muy corta (ej: A -> G), no hay nodos intermedios para cambiar.
        if len(ruta) < 3:
            return ruta

        # Hacemos una copia para no modificar la ruta original
        ruta_vecina = list(ruta)
        
        # Elegimos el índice de un nodo intermedio para cambiar (ni el primero ni el último)
        idx_a_cambiar = random.randint(1, len(ruta_vecina) - 2)
        
        # Identificamos los nodos clave: el que está antes, el que cambiamos y el que está después
        nodo_anterior = ruta_vecina[idx_a_cambiar - 1]
        nodo_siguiente = ruta_vecina[idx_a_cambiar + 1]

        # Buscamos los vecinos del nodo ANTERIOR como posibles candidatos para el reemplazo
        vecinos_candidatos = list(self.nodos[nodo_anterior].keys())
        
        # Intentamos hasta 5 veces encontrar un reemplazo válido
        for _ in range(5): 
            if not vecinos_candidatos: break # No hay más candidatos para probar
            
            # Escogemos un nuevo nodo al azar
            nuevo_nodo = random.choice(vecinos_candidatos)
            vecinos_candidatos.remove(nuevo_nodo) # Lo quitamos para no volver a elegirlo

            # CONDICIÓN CLAVE: La nueva ruta solo es válida si el `nuevo_nodo`
            # se puede conectar con el `nodo_siguiente` en la ruta.
            if nuevo_nodo != nodo_siguiente and nodo_siguiente in self.nodos[nuevo_nodo]:
                # Si es válida, hacemos el cambio y devolvemos la nueva ruta
                ruta_vecina[idx_a_cambiar] = nuevo_nodo
                return ruta_vecina
        
        # Si después de varios intentos no se encuentra un vecino válido, 
        # devolvemos la ruta original sin cambios.
        return ruta

# ... el resto de tu código (la definición del diccionario, el llenado del grafo, etc.)
# no necesita ningún cambio.

graph={
    "A": {"B": 20, "C": 20},
    "B": {"A": 20, "E": 5},
    "C": {"A": 20, "D": 10},
    "D": {"C": 10, "E": 15, "F": 20, "G":25},
    "E": {"B": 5,  "D": 15},
    "F": {"D": 20, "G": 30},
    "G": {"F": 30, "D": 25}
}

grafo = Grafoponderado()

for nodo, conexiones in graph.items():
    for vecino, peso in conexiones.items():
        grafo.agregar_arista(nodo, vecino, peso, bidireccional=False)

grafo.mostrar_grafo()

# --- CÓDIGO PARA MOSTRAR LOS RESULTADOS DE BFS ---

# Define el punto de inicio y el de fin
nodo_inicio = 'B'
nodo_fin = 'D'

print(f"\n--- Buscando la ruta más corta en paradas (BFS) desde {nodo_inicio} hasta {nodo_fin} ---")

# 1. Llama al método BFS y guarda el resultado en una variable
ruta_encontrada = grafo.encontrar_ruta_bfs(nodo_inicio, nodo_fin)

# 2. Verifica si la ruta encontrada no es None
if ruta_encontrada:
    # Si se encontró una ruta, procedemos a mostrar los detalles
    
    # 3. Calcula el peso de la ruta encontrada
    peso_total = grafo.calcular_peso_ruta(ruta_encontrada)
    
    # 4. Imprime toda la información
    print(f"Ruta encontrada: {' -> '.join(ruta_encontrada)}")
    print(f"   - Número de paradas (aristas): {len(ruta_encontrada) - 1}")
    print(f"   - Peso total de la ruta: {peso_total}")

else:
    # Si el método devolvió None, significa que no hay conexión
    print(f"No se encontró ninguna ruta posible entre {nodo_inicio} y {nodo_fin}.")

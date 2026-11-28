import time
import csv
import os
from DataStructures.Graph import digraph as D
from DataStructures.Graph import bfs as BFS
from DataStructures.List import array_list as al
from DataStructures.Map import map_linear_probing as mlp
from DataStructures.Stack import stack as st

csv.field_size_limit(2147483647)
# La carpeta Data esta junto a la carpeta App, sin importar desde donde se ejecute
data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Data") + os.sep


def new_logic():
    """
    Crea el catalogo para almacenar las estructuras de datos
    """
    return {"grafo_dirigido": D.new_graph(1000),
            "grafo_no_dirigido": D.new_graph(1000),
            "info_arcos": mlp.new_map(1000, 0.5),
            "info_arcos_no_dirigido": mlp.new_map(1000, 0.5)}


# Funciones para la carga de datos

def load_data(catalog, filename):
    """
    Carga los datos del reto.
    filename es el sufijo del tamaño de los archivos (ej: "05", "25", "50", "75", "100"),
    es decir se leen nodes-<filename>.csv y edges-<filename>.csv, cada uno una sola vez.

    Grafo dirigido: un arco por cada registro del archivo de arcos.
    Grafo no dirigido: los mismos arcos mas, por cada registro con oneway=True, el arco
    inverso (mismas propiedades y mismo edge_id). Solo lo usa el Req. 5.
    info_arcos: mapa (source, target) -> registro completo del arco del grafo dirigido.
    info_arcos_no_dirigido: lo mismo para el grafo no dirigido (incluye los arcos inversos).
    """
    grafo = catalog["grafo_dirigido"]
    grafo_nd = catalog["grafo_no_dirigido"]

    with open(data_dir + "nodes-" + filename + ".csv", encoding="utf-8") as archivo:
        for nodo in csv.DictReader(archivo):
            nodo["node_id"] = int(nodo["node_id"])
            nodo["latitude"] = float(nodo["latitude"])
            nodo["longitude"] = float(nodo["longitude"])
            nodo["traffic_signal"] = nodo["traffic_signal"] == "True"
            D.insert_vertex(grafo, nodo["node_id"], nodo)
            D.insert_vertex(grafo_nd, nodo["node_id"], nodo)

    with open(data_dir + "edges-" + filename + ".csv", encoding="utf-8") as archivo:
        for arco in csv.DictReader(archivo):
            arco["edge_id"] = int(arco["edge_id"])
            arco["source"] = int(arco["source"])
            arco["target"] = int(arco["target"])
            arco["distance_m"] = float(arco["distance_m"])
            arco["speed_kph"] = float(arco["speed_kph"])
            arco["travel_time_s"] = float(arco["travel_time_s"])
            arco["oneway"] = arco["oneway"] == "True"
            D.add_edge(grafo, arco["source"], arco["target"], arco["distance_m"])
            mlp.put(catalog["info_arcos"], (arco["source"], arco["target"]), arco)

            D.add_edge(grafo_nd, arco["source"], arco["target"], arco["distance_m"])
            mlp.put(catalog["info_arcos_no_dirigido"], (arco["source"], arco["target"]), arco)
            if arco["oneway"] and not mlp.contains(catalog["info_arcos_no_dirigido"],
                                                   (arco["target"], arco["source"])):
                inverso = dict(arco)
                inverso["source"] = arco["target"]
                inverso["target"] = arco["source"]
                D.add_edge(grafo_nd, inverso["source"], inverso["target"], inverso["distance_m"])
                mlp.put(catalog["info_arcos_no_dirigido"],
                        (inverso["source"], inverso["target"]), inverso)

    return catalog

# Funciones de consulta sobre el catálogo


def req_1(catalog, origen, destino):
    """
    Retorna el resultado del requerimiento 1: ruta con el menor numero de segmentos
    entre dos intersecciones (BFS sobre el grafo dirigido).

    Solucion:
        1. Validar que el origen y el destino existan en el grafo.
        2. Ejecutar BFS desde el origen.
        3. Si el destino no es alcanzable, retornar un mensaje de error.
        4. Reconstruir el camino con path_to (una pila, del origen al destino).
        5. Recorrer el camino sumando distancia y tiempo de cada arco.

    Retorna un diccionario con "nodos", "arcos", "distancia_total" y "tiempo_total",
    o un diccionario con la llave "error" si no hay ruta.
    """
    grafo = catalog["grafo_dirigido"]

    if not D.contains_vertex(grafo, origen):
        return {"error": "El nodo de origen " + str(origen) + " no existe en el grafo."}
    if not D.contains_vertex(grafo, destino):
        return {"error": "El nodo de destino " + str(destino) + " no existe en el grafo."}

    visitados = BFS.bfs(grafo, origen)
    if not BFS.has_path_to(destino, visitados):
        return {"error": "No existe una ruta entre el nodo " + str(origen) +
                " y el nodo " + str(destino) + "."}

    camino = BFS.path_to(destino, visitados)
    nodos = al.new_list()
    arcos = al.new_list()
    distancia_total = 0.0
    tiempo_total = 0.0
    anterior = None
    while not st.is_empty(camino):
        actual = st.pop(camino)
        al.add_last(nodos, D.get_vertex_information(grafo, actual))
        if anterior is not None:
            arco = mlp.get(catalog["info_arcos"], (anterior, actual))
            al.add_last(arcos, arco)
            distancia_total += arco["distance_m"]
            tiempo_total += arco["travel_time_s"]
        anterior = actual

    return {"nodos": nodos,
            "arcos": arcos,
            "distancia_total": distancia_total,
            "tiempo_total": tiempo_total}


def req_2(catalog):
    """
    Retorna el resultado del requerimiento 2
    """
    # TODO: Modificar el requerimiento 2
    pass


def req_3(catalog):
    """
    Retorna el resultado del requerimiento 3
    """
    # TODO: Modificar el requerimiento 3
    pass


def req_4(catalog):
    """
    Retorna el resultado del requerimiento 4
    """
    # TODO: Modificar el requerimiento 4
    pass


def req_5(catalog):
    """
    Retorna el resultado del requerimiento 5
    """
    # TODO: Modificar el requerimiento 5
    pass

def req_6(catalog):
    """
    Retorna el resultado del requerimiento 6
    """
    # TODO: Modificar el requerimiento 6
    pass


# Funciones para medir tiempos de ejecucion

def get_time():
    """
    devuelve el instante tiempo de procesamiento en milisegundos
    """
    return float(time.perf_counter()*1000)


def delta_time(start, end):
    """
    devuelve la diferencia entre tiempos de procesamiento muestreados
    """
    elapsed = float(end - start)
    return elapsed

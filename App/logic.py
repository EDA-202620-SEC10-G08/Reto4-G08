import time
import csv
import os
from DataStructures.Graph import digraph as D
from DataStructures.Graph import bfs as BFS
from DataStructures.Graph import dijkstra as DIJ
from DataStructures.List import array_list as al
from DataStructures.Map import map_linear_probing as mlp
from DataStructures.Stack import stack as st
import math
from DataStructures.Graph import edge as E
from DataStructures.Graph import prim as PRIM

csv.field_size_limit(2147483647)
# La carpeta Data esta junto a la carpeta App, sin importar desde donde se ejecute
data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Data") + os.sep


def new_logic():
    """
    Crea el catalogo para almacenar las estructuras de datos
    """
    return {"grafo_dirigido": D.new_graph(1000),
            "grafo_no_dirigido": D.new_graph(1000),
            "grafo_dirigido_tiempo": D.new_graph(1000),
            "info_arcos": mlp.new_map(1000, 0.5),
            "info_arcos_no_dirigido": mlp.new_map(1000, 0.5),
            "lista_nodos": al.new_list(),
            "lista_arcos": al.new_list(),
            "grafo_semaforos": D.new_graph(1000),
            "resumen": {}}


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
    grafo_dirigido_tiempo: copia del grafo dirigido con travel_time_s como peso (grafo_dirigido
    usa distance_m); permite ejecutar Dijkstra por tiempo y por distancia.
    """
    grafo = catalog["grafo_dirigido"]
    grafo_nd = catalog["grafo_no_dirigido"]
    grafo_t = catalog["grafo_dirigido_tiempo"]
    grafo_s = catalog["grafo_semaforos"]
    semaforos = 0
    un_sentido = 0
    arco_mayor_tiempo = None
    arco_mayor_distancia = None

    with open(data_dir + "nodes-" + filename + ".csv", encoding="utf-8") as archivo:
        for nodo in csv.DictReader(archivo):
            nodo["node_id"] = int(nodo["node_id"])
            nodo["latitude"] = float(nodo["latitude"])
            nodo["longitude"] = float(nodo["longitude"])
            nodo["traffic_signal"] = nodo["traffic_signal"] == "True"
            D.insert_vertex(grafo, nodo["node_id"], nodo)
            D.insert_vertex(grafo_nd, nodo["node_id"], nodo)
            D.insert_vertex(grafo_t, nodo["node_id"], nodo)
            D.insert_vertex(grafo_s, nodo["node_id"], nodo)
            al.add_last(catalog["lista_nodos"], nodo)
            if nodo["traffic_signal"]:
                semaforos += 1

    with open(data_dir + "edges-" + filename + ".csv", encoding="utf-8") as archivo:
        for arco in csv.DictReader(archivo):
            arco["edge_id"] = int(arco["edge_id"])
            arco["source"] = int(arco["source"])
            arco["target"] = int(arco["target"])
            arco["distance_m"] = float(arco["distance_m"])
            arco["speed_kph"] = float(arco["speed_kph"])
            arco["travel_time_s"] = float(arco["travel_time_s"])
            arco["oneway"] = arco["oneway"] == "True"
            al.add_last(catalog["lista_arcos"], arco)
            if arco["oneway"]:
                un_sentido += 1
            if (arco_mayor_tiempo is None or arco["travel_time_s"] > arco_mayor_tiempo["travel_time_s"]
                    or (arco["travel_time_s"] == arco_mayor_tiempo["travel_time_s"]
                        and arco["edge_id"] < arco_mayor_tiempo["edge_id"])):
                arco_mayor_tiempo = arco
            if (arco_mayor_distancia is None or arco["distance_m"] > arco_mayor_distancia["distance_m"]
                    or (arco["distance_m"] == arco_mayor_distancia["distance_m"]
                        and arco["edge_id"] > arco_mayor_distancia["edge_id"])):
                arco_mayor_distancia = arco
            D.add_edge(grafo, arco["source"], arco["target"], arco["distance_m"])
            mlp.put(catalog["info_arcos"], (arco["source"], arco["target"]), arco)

            D.add_edge(grafo_t, arco["source"], arco["target"], arco["travel_time_s"])

            peso_s = arco["travel_time_s"]
            info_target = D.get_vertex_information(grafo, arco["target"])

            if info_target["traffic_signal"]:
                peso_s += 30
                
            D.add_edge(grafo_s, arco["source"], arco["target"], peso_s)
            
            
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

    catalog["lista_nodos"] = al.merge_sort(catalog["lista_nodos"], comparar_id_nodo)
    catalog["lista_arcos"] = al.merge_sort(catalog["lista_arcos"], comparar_id_arco)
    catalog["resumen"] = {"nodos": D.order(grafo),
                          "arcos_dirigido": D.size(grafo),
                          "arcos_no_dirigido": D.size(grafo_nd),
                          "arco_mayor_tiempo": arco_mayor_tiempo["edge_id"],
                          "arco_mayor_distancia": arco_mayor_distancia["edge_id"],
                          "semaforos": semaforos,
                          "un_sentido": un_sentido}
    return catalog


def comparar_id_nodo(nodo1, nodo2):
    return nodo1["node_id"] < nodo2["node_id"]


def comparar_id_arco(arco1, arco2):
    return arco1["edge_id"] < arco2["edge_id"]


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


def req_3(catalog, origen, destino):
    """
    Retorna el resultado del requerimiento 3
    """
    # TODO: Modificar el requerimiento 3
    
    inicio = get_time()
    
    grafo = catalog["grafo_dirigido"]
    
    if not D.contains_vertex(grafo, origen):
        return {"error": "El nodo de origen " + str(origen) + " no existe en el grafo."}
    
    if not D.contains_vertex(grafo, destino):
            return {"error": "El nodo de destino " + str(destino) + " no existe en el grafo."}
        
    estructura = DIJ.dijkstra(grafo, origen)
    
    if not DIJ.has_path_to(estructura, destino):
        return {"error": "No existe una ruta entre el nodo " + str(origen) +
        " y el nodo " + str(destino) + "."}
    
    camino = DIJ.path_to(estructura, destino)
    nodos = al.new_list()
    arcos = al.new_list()
    distancia_total = 0.0
    tiempo_total = 0.0
    anterior = None
    
    
    while not st.is_empty(camino):
        actual = st.pop(camino)
        al.add_last(nodos, D.get_vertex_information(grafo, actual))
        
        if anterior != None:
            arco = mlp.get(catalog["info_arcos"], (anterior,actual))
            al.add_last(arcos, arco)
            distancia_total += arco["distance_m"]
            tiempo_total += arco["travel_time_s"]
        
        anterior = actual
    
    
    fin = get_time() 
    
    diferencia_tiempo = delta_time(inicio, fin)
    
    return {"nodos": nodos,
        "arcos": arcos,
        "distancia_total": distancia_total,
        "tiempo_total": tiempo_total,
        "tiempo_ejecucion": diferencia_tiempo}


def contar_nodos_ruta(estructura, vertice, cuentas):
    if mlp.contains(cuentas, vertice):
        return mlp.get(cuentas, vertice)
    anterior = mlp.get(estructura["visited"], vertice)["edge_from"]
    if anterior is None:
        total = 1
    else:
        total = 1 + contar_nodos_ruta(estructura, anterior, cuentas)
    mlp.put(cuentas, vertice, total)
    return total


def req_4(catalog, origen):
    """
    Retorna el resultado del requerimiento 4: tiempos minimos y distancias minimas desde
    un nodo inicial hacia todos los nodos alcanzables (Dijkstra por tiempo y por distancia).

    Retorna un diccionario con "alcanzables", "no_alcanzables", "mas_lejano_tiempo",
    "mas_lejano_distancia" y "detalle" (lista de diccionarios ordenada por id), o un
    diccionario con la llave "error" si el nodo no existe.
    """
    grafo_distancia = catalog["grafo_dirigido"]
    grafo_tiempo = catalog["grafo_dirigido_tiempo"]

    if not D.contains_vertex(grafo_distancia, origen):
        return {"error": "El nodo " + str(origen) + " no existe en el grafo."}

    por_tiempo = DIJ.dijkstra(grafo_tiempo, origen)
    por_distancia = DIJ.dijkstra(grafo_distancia, origen)

    vertices = D.vertices(grafo_tiempo)
    ids = al.new_list()
    for i in range(al.size(vertices)):
        vertice = al.get_element(vertices, i)
        if DIJ.has_path_to(por_tiempo, vertice):
            al.add_last(ids, vertice)
    ids = al.merge_sort(ids)

    cuentas_tiempo = mlp.new_map(al.size(ids), 0.5)
    cuentas_distancia = mlp.new_map(al.size(ids), 0.5)
    detalle = al.new_list()
    mas_lejano_tiempo = None
    mas_lejano_distancia = None
    mayor_tiempo = -1.0
    mayor_distancia = -1.0
    for i in range(al.size(ids)):
        vertice = al.get_element(ids, i)
        tiempo = DIJ.dist_to(por_tiempo, vertice)
        distancia = DIJ.dist_to(por_distancia, vertice)
        al.add_last(detalle, {"id": vertice,
                              "nodos_tiempo": contar_nodos_ruta(por_tiempo, vertice, cuentas_tiempo),
                              "tiempo": tiempo,
                              "nodos_distancia": contar_nodos_ruta(por_distancia, vertice, cuentas_distancia),
                              "distancia": distancia})
        if tiempo > mayor_tiempo:
            mayor_tiempo = tiempo
            mas_lejano_tiempo = vertice
        if distancia > mayor_distancia:
            mayor_distancia = distancia
            mas_lejano_distancia = vertice

    return {"alcanzables": al.size(ids),
            "no_alcanzables": D.order(grafo_tiempo) - al.size(ids),
            "mas_lejano_tiempo": mas_lejano_tiempo,
            "mas_lejano_distancia": mas_lejano_distancia,
            "detalle": detalle}

def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    lat1, lon1, lat2, lon2 = math.radians(lat1), math.radians(lon1), math.radians(lat2), math.radians(lon2)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return R * c


def comparar_arcos_red(arco1, arco2):
    if arco1["menor"] != arco2["menor"]:
        return arco1["menor"] < arco2["menor"]
    return arco1["mayor"] < arco2["mayor"]

def req_5(catalog, origen, radio):
    """
    Retorna el resultado del requerimiento 5
    """
    # TODO: Modificar el requerimiento 5
    inicio = get_time()
    grafo = catalog["grafo_no_dirigido"]
    
    if not D.contains_vertex(grafo, origen):
        return {"error": "El nodo de origen " + str(origen) + " no existe en el grafo."}

    if radio < 0:
        return {"error": "El radio debe ser mayor o igual a 0."}
    
    visitados = BFS.bfs(grafo, origen)
    alcanzables = mlp.key_set(visitados)

    
    info_origen = D.get_vertex_information(grafo, origen)
    en_zona = mlp.new_map(al.size(alcanzables), 0.5)
    
    for i in range(al.size(alcanzables)):
        nodo_id = al.get_element(alcanzables, i)
        info = D.get_vertex_information(grafo, nodo_id)
        distancia = haversine(info_origen["latitude"], info_origen["longitude"],
                          info["latitude"], info["longitude"])
        
        if distancia <= radio:
            mlp.put(en_zona, nodo_id, True)
    
    zona = mlp.key_set(en_zona)
    
    sub = D.new_graph(al.size(zona))
    
    for i in range(al.size(zona)):
        nodo_id = al.get_element(zona, i)
        D.insert_vertex(sub, nodo_id, D.get_vertex_information(grafo, nodo_id))
    
    for i in range(al.size(zona)):
        u = al.get_element(zona, i)
        arcos_u = D.edges_vertex(grafo, u)
        for j in range(al.size(arcos_u)):
            arco = al.get_element(arcos_u, j)
            w = E.to(arco)
            if mlp.contains(en_zona, w):
                D.add_edge(sub, u, w, E.weight(arco))

    mst = PRIM.prim_mst(sub, origen)
    arcos_mst = PRIM.edges_mst(sub, mst)

    conexiones = al.new_list()
    costo_total = 0.0
    nodos_red = mlp.new_map(al.size(zona), 0.5)
    mlp.put(nodos_red, origen, True)

    for i in range(al.size(arcos_mst)):
        a = al.get_element(arcos_mst, i)
        info_arco = mlp.get(catalog["info_arcos_no_dirigido"], (a["from"], a["to"]))
        al.add_last(conexiones, {"edge_id": info_arco["edge_id"],
                                 "origen": a["from"],
                                 "destino": a["to"],
                                 "name": info_arco["name"],
                                 "distancia": a["weight"],
                                 "menor": min(a["from"], a["to"]),
                                 "mayor": max(a["from"], a["to"])})
        costo_total += a["weight"]
        mlp.put(nodos_red, a["from"], True)
        mlp.put(nodos_red, a["to"], True)

    semaforos = 0
    lista_nodos_red = mlp.key_set(nodos_red)
    for i in range(al.size(lista_nodos_red)):
        nodo_id = al.get_element(lista_nodos_red, i)
        if D.get_vertex_information(grafo, nodo_id)["traffic_signal"]:
            semaforos += 1

    conexiones = al.merge_sort(conexiones, comparar_arcos_red)

    fin = get_time()
    return {"total_nodos": mlp.size(nodos_red),
            "total_arcos": al.size(conexiones),
            "costo_total": costo_total,
            "semaforos": semaforos,
            "conexiones": conexiones,
            "tiempo_ejecucion": delta_time(inicio, fin)}

def req_6(catalog, origen, destino):
    """
    Retorna el resultado del requerimiento 6
    """
    # TODO: Modificar el requerimiento 6
    inicio = get_time()
    grafo = catalog["grafo_dirigido"]

    if not D.contains_vertex(grafo, origen):
        return {"error": "El nodo de origen " + str(origen) + " no existe en el grafo."}

    if not D.contains_vertex(grafo, destino):
        return {"error": "El nodo de destino " + str(destino) + " no existe en el grafo."}
    
    estructura_ida = DIJ.dijkstra(catalog["grafo_semaforos"], origen)
    
    if not DIJ.has_path_to(estructura_ida, destino):
        return {"error": "No existe una ruta entre el nodo " + str(origen) +
        " y el nodo " + str(destino) + "."}
    
    
    camino = DIJ.path_to(estructura_ida, destino)
    
    
    arcos_ida = al.new_list()
    distancia_ida = 0.0
    tiempo_ida = 0.0
    semaforos_ida = 0.0
    anterior = None
    
    
    while not st.is_empty(camino):
        actual = st.pop(camino)
        
        info = D.get_vertex_information(grafo, actual)
        
        if info["traffic_signal"] and actual != origen and  actual != destino:
            tiempo_ida += 30
            semaforos_ida += 30
            
        if anterior is not None:
            arco = mlp.get(catalog["info_arcos"], (anterior, actual))
            al.add_last(arcos_ida, arco)
            distancia_ida += arco["distance_m"]
            tiempo_ida += arco["travel_time_s"]

        anterior = actual
    
    estructura_vuelta = BFS.bfs(grafo, destino)
    
    if not BFS.has_path_to(origen, estructura_vuelta):
        return {"error": "No existe una ruta entre el nodo " + str(origen) +
        " y el nodo " + str(destino) + "."}
        
    camino = BFS.path_to(origen, estructura_vuelta)
    
    distancia_vuelta = 0.0
    semaforos_vuelta = 0.0
    tiempo_vuelta = 0.0
    anterior = None
    arcos_vuelta = al.new_list()


    while not st.is_empty(camino):
        actual = st.pop(camino)
        
        
        info = D.get_vertex_information(grafo, actual)
        if info["traffic_signal"] and actual != origen and actual != destino:
            tiempo_vuelta += 30
            semaforos_vuelta += 30
            
        if anterior is not None:
            arco = mlp.get(catalog["info_arcos"], (anterior, actual))
            al.add_last(arcos_vuelta, arco)
            distancia_vuelta += arco["distance_m"]
            tiempo_vuelta += arco["travel_time_s"]

        anterior = actual
    
    fin = get_time()
    
    diferencia_tiempo = delta_time(inicio, fin)
    
    return {"arcos_ida": arcos_ida,
            "distancia_ida": distancia_ida,
            "tiempo_ida": tiempo_ida,
            "semaforos_ida": semaforos_ida,
            "arcos_vuelta": arcos_vuelta,
            "distancia_vuelta": distancia_vuelta,
            "tiempo_vuelta": tiempo_vuelta,
            "semaforos_vuelta": semaforos_vuelta,
            "tiempo_ejecucion": diferencia_tiempo
            }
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

import sys
from App import logic
from DataStructures.Graph import digraph as D
from DataStructures.List import array_list as al

sys.setrecursionlimit(1000 * 10)


def new_logic():
    """
        Se crea una instancia del controlador
    """
    return logic.new_logic()

def print_menu():
    print("Bienvenido")
    print("0- Cargar información")
    print("1- Ejecutar Requerimiento 1")
    print("2- Ejecutar Requerimiento 2")
    print("3- Ejecutar Requerimiento 3")
    print("4- Ejecutar Requerimiento 4")
    print("5- Ejecutar Requerimiento 5")
    print("6- Ejecutar Requerimiento 6")
    print("7- Salir")

def load_data(control):
    """
    Carga los datos
    """
    tamanos = ["05", "25", "50", "75", "100"]
    print("Seleccione el tamaño de los archivos (% del dataset): 05, 25, 50, 75, 100")
    opcion = input().strip()
    if opcion not in tamanos:
        print("Opción errónea, se usará 05.")
        opcion = "05"
    inicio = logic.get_time()
    logic.load_data(control, opcion)
    fin = logic.get_time()
    print("Tiempo de carga (ms):", round(logic.delta_time(inicio, fin), 2))
    resumen = control["resumen"]
    print("Total de nodos cargados:", resumen["nodos"])
    print("Total de arcos del grafo dirigido:", resumen["arcos_dirigido"])
    print("Total de arcos del grafo no dirigido:", resumen["arcos_no_dirigido"])
    print("Id del arco con mayor tiempo estimado:", resumen["arco_mayor_tiempo"])
    print("Id del arco con mayor distancia:", resumen["arco_mayor_distancia"])
    print("Número de nodos con traffic_signal=true:", resumen["semaforos"])
    print("Número de arcos de un solo sentido (oneway=True):", resumen["un_sentido"])

    filas_nodos = []
    for nodo in primeros_y_ultimos(control["lista_nodos"], 10, 5):
        filas_nodos.append([nodo["node_id"], nodo["latitude"], nodo["longitude"], nodo["traffic_signal"]])
    print("\nCinco primeros y cinco últimos nodos (ordenados por node_id):")
    imprimir_tabla(["Id", "Latitud", "Longitud", "Semáforo"], filas_nodos)

    filas_arcos = []
    for arco in primeros_y_ultimos(control["lista_arcos"], 10, 5):
        filas_arcos.append([arco["edge_id"], arco["source"], arco["target"], arco["distance_m"],
                            arco["speed_kph"], arco["travel_time_s"], arco["highway"]])
    print("\nCinco primeros y cinco últimos arcos (ordenados por edge_id):")
    imprimir_tabla(["Id", "Origen", "Destino", "Distancia (m)", "Velocidad (km/h)",
                    "Tiempo (s)", "Clasificación de vía"], filas_arcos)
    print()


def print_data(control, id):
    """
        Función que imprime un dato dado su ID
    """
    #TODO: Realizar la función para imprimir un elemento
    pass

def imprimir_tabla(columnas, filas):
    """
    Imprime una tabla de texto alineada (sin librerías externas)
    """
    anchos = []
    for i in range(len(columnas)):
        ancho = len(columnas[i])
        for fila in filas:
            if len(str(fila[i])) > ancho:
                ancho = len(str(fila[i]))
        anchos.append(ancho)
    linea = "+" + "+".join("-" * (a + 2) for a in anchos) + "+"
    print(linea)
    print("| " + " | ".join(columnas[i].ljust(anchos[i]) for i in range(len(columnas))) + " |")
    print(linea)
    for fila in filas:
        print("| " + " | ".join(str(fila[i]).ljust(anchos[i]) for i in range(len(columnas))) + " |")
    print(linea)


def primeros_y_ultimos(lista, limite, n):
    """
    Retorna una lista de Python con todos los elementos si hay hasta "limite",
    o con los primeros n y los ultimos n si hay mas.
    """
    total = al.size(lista)
    elementos = []
    if total <= limite:
        for i in range(total):
            elementos.append(al.get_element(lista, i))
    else:
        for i in range(n):
            elementos.append(al.get_element(lista, i))
        for i in range(total - n, total):
            elementos.append(al.get_element(lista, i))
    return elementos


def print_req_1(control):
    """
        Función que imprime la solución del Requerimiento 1 en consola
    """
    # Paso 1: pedir los datos al usuario
    try:
        origen = int(input("Id del nodo de origen: "))
        destino = int(input("Id del nodo de destino: "))
    except ValueError:
        print("Los identificadores de los nodos deben ser números enteros.\n")
        return

    # Paso 2: llamar a la lógica
    inicio = logic.get_time()
    resultado = logic.req_1(control, origen, destino)
    fin = logic.get_time()

    # Paso 3: imprimir el resultado
    if "error" in resultado:
        print("\n" + resultado["error"] + "\n")
        return

    nodos = resultado["nodos"]
    arcos = resultado["arcos"]
    print("\nTiempo de ejecución (ms):", round(logic.delta_time(inicio, fin), 2))
    print("Número total de nodos de la ruta:", al.size(nodos))
    print("Número total de segmentos (arcos) de la ruta:", al.size(arcos))
    print("Distancia total de la ruta (m):", round(resultado["distancia_total"], 2))
    print("Tiempo estimado total de viaje (s):", round(resultado["tiempo_total"], 2))

    filas_nodos = []
    for nodo in primeros_y_ultimos(nodos, 10, 5):
        filas_nodos.append([nodo["node_id"], nodo["latitude"], nodo["longitude"]])
    print("\nNodos de la ruta (del origen al destino):")
    imprimir_tabla(["Id del nodo", "Latitud", "Longitud"], filas_nodos)

    filas_arcos = []
    for arco in primeros_y_ultimos(arcos, 10, 5):
        nombre = arco["name"]
        if nombre is None or nombre.strip() == "":
            nombre = "Vía sin nombre"
        filas_arcos.append([arco["edge_id"], nombre, arco["speed_kph"]])
    print("\nSegmentos de la ruta (en el orden de la ruta):")
    imprimir_tabla(["Id del arco", "Nombre de la vía", "Velocidad estimada (km/h)"], filas_arcos)
    print()


def print_req_2(control):
    """
        Función que imprime la solución del Requerimiento 2 en consola
    """
    # TODO: Imprimir el resultado del requerimiento 2
    pass


def print_req_3(control):
    """
        Función que imprime la solución del Requerimiento 3 en consola
    """
    # TODO: Imprimir el resultado del requerimiento 3
    origen = int(input("Id del nodo de origen: "))
    destino = int(input("Id del nodo de destino: "))
    
    resultado = logic.req_3(control, origen, destino)

    if "error" in resultado:
        print(resultado["error"])
        return
    
    print("\nTiempo de ejecución (ms):", round(resultado["tiempo_ejecucion"], 2))
    print("Distancia total (m):", resultado["distancia_total"])
    print("Tiempo estimado total de viaje (s):", resultado["tiempo_total"])
    print("Número de nodos:", al.size(resultado["nodos"]))
    print("Número de segmentos:", al.size(resultado["arcos"]))
        
    filas_nodos = []
    for nodo in primeros_y_ultimos(resultado["nodos"], 10, 5):
        filas_nodos.append([nodo["node_id"], nodo["latitude"], nodo["longitude"]])
    print("\nNodos de la ruta (del origen al destino):")
    imprimir_tabla(["Id", "Latitud", "Longitud"], filas_nodos)

    filas_arcos = []
    for arco in primeros_y_ultimos(resultado["arcos"], 20, 10):
        nombre = arco["name"]
        if nombre is None or nombre.strip() == "":
            nombre = "Vía sin nombre"
        filas_arcos.append([arco["edge_id"], nombre, round(arco["distance_m"], 2)])
    print("\nSegmentos de la ruta (en el orden de la ruta):")
    imprimir_tabla(["Id del arco", "Nombre de la vía", "Longitud (m)"], filas_arcos)
    print()

def print_req_4(control):
    """
        Función que imprime la solución del Requerimiento 4 en consola
    """
    try:
        origen = int(input("Id del nodo inicial: "))
    except ValueError:
        print("El identificador del nodo debe ser un número entero.\n")
        return

    inicio = logic.get_time()
    resultado = logic.req_4(control, origen)
    fin = logic.get_time()

    if "error" in resultado:
        print("\n" + resultado["error"] + "\n")
        return

    print("\nTiempo de ejecución (ms):", round(logic.delta_time(inicio, fin), 2))
    print("Total de nodos alcanzables (incluyendo el inicial):", resultado["alcanzables"])
    print("Total de nodos no alcanzables:", resultado["no_alcanzables"])
    print("Nodo alcanzable más lejano en tiempo:", resultado["mas_lejano_tiempo"])
    print("Nodo alcanzable más lejano en distancia:", resultado["mas_lejano_distancia"])

    filas = []
    for nodo in primeros_y_ultimos(resultado["detalle"], 20, 10):
        filas.append([nodo["id"],
                      nodo["nodos_tiempo"], round(nodo["tiempo"], 2),
                      nodo["nodos_distancia"], round(nodo["distancia"], 2)])
    print("\nNodos alcanzables (ordenados por id):")
    imprimir_tabla(["Id", "Nodos ruta tiempo mínimo", "Tiempo mínimo (s)",
                    "Nodos ruta distancia mínima", "Distancia mínima (m)"], filas)
    print()


def print_req_5(control):
    """
        Función que imprime la solución del Requerimiento 5 en consola
    """
    # TODO: Imprimir el resultado del requerimiento 5
    
    origen = int(input("Id del nodo inicial: "))
    radio = float(input("Radio de la zona (km): "))

    resultado = logic.req_5(control, origen, radio)

    if "error" in resultado:
        print("\n" + resultado["error"] + "\n")
        return

    print("\nTiempo de ejecución (ms):", resultado["tiempo_ejecucion"])
    print("Número total de nodos de la red:", resultado["total_nodos"])
    print("Número total de arcos de la red:", resultado["total_arcos"])
    print("Costo total de la red (m):", resultado["costo_total"])
    print("Número de semáforos en la red:", resultado["semaforos"])

    filas = []
    for conexion in primeros_y_ultimos(resultado["conexiones"], 20, 10):
        nombre = conexion["name"]
        if nombre is None or nombre.strip() == "":
            nombre = "Vía sin nombre"
        filas.append([conexion["edge_id"], conexion["origen"], conexion["destino"],
                      nombre, round(conexion["distancia"], 2)])
    print("\nConexiones de la red (ordenadas por vértice menor y luego mayor):")
    imprimir_tabla(["Id del arco", "Nodo origen", "Nodo destino", "Nombre de la vía",
                    "Distancia (m)"], filas)
    print()


def print_req_6(control):
    """
        Función que imprime la solución del Requerimiento 6 en consola
    """
    # TODO: Imprimir el resultado del requerimiento 6
    origen = int(input("Id del nodo de origen: "))
    destino = int(input("Id del nodo de destino: "))
    
    resultado = logic.req_6(control, origen, destino)

    if "error" in resultado:
        print(resultado["error"])
        return

    print("Tiempo de ejecución (ms):", resultado["tiempo_ejecucion"])
    
    print("Ruta Ida con Dijkstra, la que se encarga de obtener el camino con menor peso:")
    print("Distancia total:", resultado["distancia_ida"])
    print("Tiempo total (s):", resultado["tiempo_ida"])
    print("Tiempo detenido en semáforos:", resultado["semaforos_ida"])
    print("Número de arcos:", al.size(resultado["arcos_ida"]))


    filas_ida = []
    for arco in primeros_y_ultimos(resultado["arcos_ida"], 20, 10):
        nombre = arco["name"]
        if nombre is None or nombre.strip() == "":
            nombre = "Vía sin nombre"
        filas_ida.append([arco["edge_id"], nombre,
                          round(arco["travel_time_s"], 2), round(arco["distance_m"], 2)])
    imprimir_tabla(["Id del arco", "Nombre de la vía", "Tiempo (s)", "Longitud (m)"], filas_ida)


    print("Ruta Vuelta con BFS, menos arcos:")
    print("Distancia total:", resultado["distancia_vuelta"])
    print("Tiempo total:",resultado["tiempo_vuelta"])
    print("Tiempo detenido en semáforos :", resultado["semaforos_vuelta"])
    print("Número de arcos:", al.size(resultado["arcos_vuelta"]))

    filas_vuelta = []
    for arco in primeros_y_ultimos(resultado["arcos_vuelta"], 20, 10):
        nombre = arco["name"]
        if nombre is None or nombre.strip() == "":
            nombre = "Vía sin nombre"
        filas_vuelta.append([arco["edge_id"], nombre,
                             round(arco["travel_time_s"], 2), round(arco["distance_m"], 2)])
    imprimir_tabla(["Id del arco", "Nombre de la vía", "Tiempo (s)", "Longitud (m)"], filas_vuelta)
    print()


# Se crea la lógica asociado a la vista
control = new_logic()

# main del ejercicio
def main():
    """
    Menu principal
    """
    working = True
    #ciclo del menu
    while working:
        print_menu()
        inputs = input('Seleccione una opción para continuar\n')
        if int(inputs) == 0:
            print("Cargando información de los archivos ....\n")
            data = load_data(control)
        elif int(inputs) == 1:
            print_req_1(control)

        elif int(inputs) == 2:
            print_req_2(control)

        elif int(inputs) == 3:
            print_req_3(control)

        elif int(inputs) == 4:
            print_req_4(control)

        elif int(inputs) == 5:
            print_req_5(control)

        elif int(inputs) == 6:
            print_req_6(control)

        elif int(inputs) == 7:
            working = False
            print("\nGracias por utilizar el programa") 
        else:
            print("Opción errónea, vuelva a elegir.\n")
    sys.exit(0)

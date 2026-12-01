from DataStructures.Graph import digraph as D
from DataStructures.Graph import prim_structure as ps
from DataStructures.Map import map_linear_probing as mlp
from DataStructures.Priority_queue import priority_queue as pq
from DataStructures.List import array_list as al
from DataStructures.Graph import edge as E
import math


def prim_mst(my_graph, source):
    estructura = ps.new_prim_structure(source, D.order(my_graph))
    if D.contains_vertex(my_graph, source):
        vertices = D.vertices(my_graph)
        for i in range(al.size(vertices)):
            vertice = al.get_element(vertices, i)
            mlp.put(estructura["dist_to"], vertice, math.inf)
            mlp.put(estructura["marked"], vertice, False)
            mlp.put(estructura["edge_from"], vertice, None)

        mlp.put(estructura["dist_to"], source, 0.0)
        pq.insert(estructura["pq"], 0.0, source)

        while not pq.is_empty(estructura["pq"]):
            v = pq.remove(estructura["pq"])
            mlp.put(estructura["marked"], v, True)

            arcos = D.edges_vertex(my_graph, v)
            for i in range(al.size(arcos)):
                arco = al.get_element(arcos, i)
                destino = E.to(arco)
                peso = E.weight(arco)
                marcado_w = mlp.get(estructura["marked"], destino)
                dist_w = mlp.get(estructura["dist_to"], destino)

                if not marcado_w and peso < dist_w:
                    mlp.put(estructura["edge_from"], destino, v)
                    mlp.put(estructura["dist_to"], destino, peso)
                    if pq.contains(estructura["pq"], destino):
                        pq.improve_priority(estructura["pq"], peso, destino)
                    else:
                        pq.insert(estructura["pq"], peso, destino)
    return estructura


def edges_mst(my_graph, estructura):
    arcos = al.new_list()
    vertices = mlp.key_set(estructura["edge_from"])
    for i in range(al.size(vertices)):
        w = al.get_element(vertices, i)
        v = mlp.get(estructura["edge_from"], w)
        if v is not None:
            al.add_last(arcos, {"from": v, "to": w,
                                "weight": mlp.get(estructura["dist_to"], w)})
    return arcos


def weight_mst(my_graph, estructura):
    total = 0.0
    arcos = edges_mst(my_graph, estructura)
    for i in range(al.size(arcos)):
        total += al.get_element(arcos, i)["weight"]
    return total
import json
from collections import defaultdict, deque
from typing import Dict, List, Set, Tuple


AdjList = List[List[str]]                               
Graph = Dict[str, AdjList]                              
CompDict = Dict[str, Graph]                             


def build_in_degree(g: Graph) -> Dict[str, int]:

    indeg = defaultdict(int)
    # Ensure every key appears in the dict (even if it later has indegree 0)
    for node in g:
        indeg[node] = indeg[node] # just creates entry with default 0


    for src, edges in g.items():
        for tgt, _label in edges:
            indeg[tgt] += 1
            # also make sure target node exists in the dictionary (might be leaf)
            if tgt not in g:
                indeg[tgt] = indeg[tgt] # creates entry with default 0

    return indeg


def bfs_component(start: str, g: Graph, visited: Set[str]) -> Graph:

    comp: Graph = {}
    q = deque([start])
    visited.add(start)

    while q:
        cur = q.popleft()
        # copy the adjacency list - it may be absent for leaf nodes
        comp[cur] = g.get(cur, [])

        for tgt, _label in comp[cur]:
            if tgt not in visited:
                visited.add(tgt)
                q.append(tgt)

    return comp


def split_into_components(g: Graph) -> CompDict:

    indeg = build_in_degree(g)

    # all nodes that have no incoming edge become potential roots
    roots = [node for node, deg in indeg.items() if deg == 0]

    components: CompDict = {}
    visited: Set[str] = set()

    for r in roots:
        if r in visited:
            
            continue
        comp_graph = bfs_component(r, g, visited)
        components[r] = comp_graph
    return components  #ignore cyclic components
    # If there are nodes left that were not reachable from any zero-indegree node
    # (possible only when there are cycles without a true source), treat each
    # remaining unvisited node as its own component.
    leftovers = set(g.keys()) - visited
    for node in leftovers:

        comp_graph = bfs_component(node, g, visited)
        components[node] = comp_graph

    return components
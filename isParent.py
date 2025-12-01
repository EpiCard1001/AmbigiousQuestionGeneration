# TODO: handle circular graphs

def populate(node,graph, visited, CanBeParent,relation):
    if node not in visited:
        visited[node] = True
        ans = 0
        if node in graph:
            for child in graph[node]:
                if child[1] == relation:
                    ans = 1
            
                ans = max(ans, populate(child[0], graph, visited, CanBeParent,relation))
        CanBeParent[node] = ans
        return ans
    else:
        return CanBeParent.get(node, 0)


def isParentToReleationName(graph, relation):
    visited = {}
    CanBeParent = {}
    for node in graph :
        populate(node, graph, visited, CanBeParent,relation)
    return CanBeParent
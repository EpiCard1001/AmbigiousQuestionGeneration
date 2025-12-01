# Helpers to traverse the graph and build clarification structures for ambiguous relations

def clarify2(currentNode,edge,lastUserChoice,lastUserChoice_rel,currentPath,graph , 
            user_query_relation_name , contains_relation_name):
    # Recursive helper to explore paths and assemble clarification/answer structures
    # append currentPath to a text file
    # with open("opt.txt","a") as f:
    #     f.write(str(currentPath)+"\n")
    
    currentPath.append([currentNode,edge])
    # addedCurrentNode = 0
    # if currentNode not in graph :
    #     currentPath.pop()
    #     return

    candidates = []
    return_dic = {}
    candidate_node = {}                    
    # path.append(currentNode)
    # # print(currentNode)
    addedCurrentNode = 0
    if currentNode not in graph :
        # If node missing, return an error-oriented result
        currentPath.pop()
        return_dic["ambiguous"] = False 
        return_dic["error"] = True  
        # for node in graph[currentNode]:
        # if node[1] == user_query_relation_name:
        #         return_dic["answer"].append([node[0],user_query_relation_name])
        return return_dic
    for node in graph[currentNode] :
        # Collect candidate edges/nodes that may resolve the relation
        if contains_relation_name[node[0]] ==1  and candidate_node.get(node[0],0)==0:
            candidates.append(node)
            candidate_node[node[0]] = 1
        if node[1] == user_query_relation_name and addedCurrentNode ==0:
            candidates.append([currentNode,user_query_relation_name])
            addedCurrentNode = 1

    # If only one candidate, continue traversal or build final answer
    if(len(candidates) ==1):
        if candidates[0][0] != currentNode:
            return_dic = clarify2(candidates[0][0],candidates[0][1],lastUserChoice,
                                lastUserChoice_rel,currentPath,graph ,
                                user_query_relation_name , contains_relation_name)
        else:
            # Single candidate that is current node: produce final answer block
            return_dic["ambiguous"] = False
            return_dic["currentPath"] = currentPath.copy()
            return_dic["FinalAnswer"] = []

            for node in graph[currentNode]:
                if node[1] == user_query_relation_name:
                    return_dic["FinalAnswer"].append([node[0],user_query_relation_name])

    # If multiple candidates, mark ambiguous and prepare clarification options
    elif (len(candidates) >1):
        return_dic["ambiguous"] = True
        return_dic["currentPath"] = currentPath.copy()
        return_dic["clarificationOptions"] = candidates
        return_dic["user"] = {}
        for input in candidates:
            if input[0] != currentNode:
                return_dic["user"][input[0]] = clarify2(input[0],input[1],input[0],
                                    input[1],currentPath,graph ,
                                    user_query_relation_name ,
                                    contains_relation_name)
            else :
                nd = []
                for node in graph[currentNode]:
                    if node[1] == user_query_relation_name:
                        nd.append([node[0],user_query_relation_name])
                return_dic["user"][input[0]]=   ({"ambiguous": False, 
                                                "currentPath": currentPath.copy(),
                                                "FinalAnswer": nd})

    currentPath.pop()

    return return_dic

# Public entry: clarify ambiguity starting from a user-referring component
def clarifyAmbiguity2(userReferringComponent, graph , user_query_relation_name,
                    contains_relation_name):

    # Initialize path and invoke recursive clarifier
    currentPath = []

    finald = clarify2(userReferringComponent,"##&first",userReferringComponent,
                    "##&first",currentPath,graph , user_query_relation_name ,
                    contains_relation_name)

    return finald

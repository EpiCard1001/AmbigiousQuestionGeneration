# Main script for ambiguous question generation over a graph
import json

from componentExtractor import split_into_components
from isParent import isParentToReleationName
from clarifyAllAmbiguity import clarifyAmbiguity2

# Load graph from disk
with open('graph.json', 'r', encoding='utf-8') as f:
    graph = json.load(f)
story_id = "storyID"


# Build mapping from relation name to its parent nodes
relation_name_parent = {}

for node in graph:
    for edges in graph[node]:
        relation_name_parent[edges[1]] = relation_name_parent.get(edges[1],{})
        relation_name_parent[edges[1]][node] = 1

# Collect relations that appear under multiple parents (ambiguous relations)
relation_list = []
# print(relation_name_parent)
for relation_name in relation_name_parent:
    if len(relation_name_parent[relation_name])>1 :
        relation_list.append(relation_name)

# Prepare final output structure
FinalJS = {}
FinalJS[story_id] = {}
components = split_into_components(graph)
# print(components)

# Process each ambiguous relation and generate clarification options
for user_query_relation_name in relation_list :
    js_data ={}
    # js_data["relation_name"] = user_query_relation_name

    # contains_relation_name = isParentToReleationName(graph,user_query_relation_name)
    # print(contains_relation_name)
    # print(components)
    # with open("comp.json","w") as f:
    #     json.dump(components,f,indent=4)

    candidatesToClearAmbiguity = []

    # Find candidate components that reference the relation
    for startNode in components :
        ans = 0
        for nodes in components[startNode]:
            for edges in components[startNode][nodes]:
                if edges[1] == user_query_relation_name:
                    ans = 1
                    break
            if ans == 1 :
                break
        if ans == 1:
            candidatesToClearAmbiguity.append(startNode)
    # js_data["components"] = {"choices":candidatesToClearAmbiguity}
    # js_data["components"]["path"] =[]
    if len(candidatesToClearAmbiguity) != 1 :
        js_data["ambiguous"] = True 
        nlp = []
        for opt in candidatesToClearAmbiguity:
            nlp.append([opt,"@@start"])
        js_data["clarificationOptions"] = nlp 
        js_data["user"] = {}
        for userReferingComponent in candidatesToClearAmbiguity:
            contains_relation_name = isParentToReleationName(components[userReferingComponent],user_query_relation_name)
            try:
                path = clarifyAmbiguity2(userReferingComponent,components[userReferingComponent],user_query_relation_name,contains_relation_name)
                js_data["user"][userReferingComponent] = path 

            except Exception as e :
                print("error for  - ", user_query_relation_name,"\nerror  - ", e)
        FinalJS[story_id][user_query_relation_name] = js_data
    else:
        userReferingComponent = candidatesToClearAmbiguity[0]
        contains_relation_name = isParentToReleationName(components[userReferingComponent],user_query_relation_name)
        try:
            FinalJS[story_id][user_query_relation_name] = clarifyAmbiguity2(userReferingComponent,components[userReferingComponent],user_query_relation_name,contains_relation_name)
        except Exception as e :
            print("error for  - ", user_query_relation_name,"\nerror  - ", e)

# Write output to JSON file
with open("alog_opt2.json","w") as f:
    json.dump(FinalJS,f,indent=4)

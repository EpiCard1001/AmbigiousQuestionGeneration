import json
from nltk.translate.bleu_score import sentence_bleu, corpus_bleu
from nltk.tokenize import word_tokenize

# input
groundTruthPath = "alog_opt2.json"
modelResponsePath = "expectedLLMOutput.json"

# metrics
# positive - ambiguous
metrics = {
    "true_positives": 0,
    "true_negatives": 0,
    "false_negative": 0,
    "false_positive": 0,

    # positive : choice
    "true_positives_choice": 0,
    "false_positive_choice": 0,
    "false_negative_choice": 0,

    # positive : Final answers
    "true_positives_final_answer": 0,
    "false_positive_final_answer": 0,
    "false_negative_final_answer": 0
}


def oneInAnother(a, b):
    # ref = word_tokenize(a.lower())
    # cand = word_tokenize(b.lower())
    # score = sentence_bleu([ref],cand, weights=(1,0,0,0))
    # print(a, " ", b, "\n")
    # print(score, "\n")
    # return score > 0.5
    if a.lower() in b.lower() or b.lower() in a.lower():
        return True
    return False

def check(groundTruthForRelationship, modelResponseForRelationship, metrics):
    commonMap = {}
    # print(groundTruthForRelationship)
    # print()
    # print(modelResponseForRelationship)
    if modelResponseForRelationship["ambiguous"] == True and groundTruthForRelationship["ambiguous"] == True:
        metrics["true_positives"] += 1

        for choiceModel in modelResponseForRelationship["clarificationOptions"]:
            Bool = False
            for choiceTruth in groundTruthForRelationship["clarificationOptions"]:
                if oneInAnother(choiceModel, choiceTruth[0]):
                    commonMap[choiceModel] = choiceTruth[0]
                    metrics["true_positives_choice"] += 1

                    Bool = True
                    break
            if Bool == False:
                metrics["false_positive_choice"] += 1
        if len(commonMap) != len(groundTruthForRelationship["clarificationOptions"]):
            metrics["false_negative_choice"] += (len(groundTruthForRelationship["clarificationOptions"]) - len(commonMap))
    
    if modelResponseForRelationship["ambiguous"] == False and groundTruthForRelationship["ambiguous"] == False:
        metrics["true_negatives"] += 1
        commonMap2 = {}
        for choiceModel in modelResponseForRelationship["FinalAnswer"]:
            Bool = False
            for choiceTruth in groundTruthForRelationship["FinalAnswer"]:
                if oneInAnother(choiceModel, choiceTruth[0]):
                    commonMap2[choiceModel] = choiceTruth[0]
                    metrics["true_positives_final_answer"] += 1
                    Bool = True
                    break
            if Bool == False:
                metrics["false_positive_final_answer"] += 1
        if len(commonMap2) != len(groundTruthForRelationship["FinalAnswer"]):
            metrics["false_negative_final_answer"] += (len(groundTruthForRelationship["FinalAnswer"]) - len(commonMap2))
    if modelResponseForRelationship["ambiguous"] == True and groundTruthForRelationship["ambiguous"] == False:
        metrics["false_positive"] += 1
    if modelResponseForRelationship["ambiguous"] == False and groundTruthForRelationship["ambiguous"] == True:
        metrics["false_negative"] += 1
    for modelOptions in commonMap:
        check(groundTruthForRelationship["user"][commonMap[modelOptions]], modelResponseForRelationship["user"][modelOptions], metrics)


with open(groundTruthPath, 'r', encoding='utf-8') as f:
    groundTruths = json.load(f)
with open(modelResponsePath, "r", encoding='utf-8') as f:
    modelResponses = json.load(f)


for storyid in modelResponses:
    groundTruth = groundTruths[storyid]
    modelResponse = modelResponses[storyid]
    for relationName in modelResponse:
        modelResponseForRelationship = modelResponse[relationName]
        groundTruthForRelationship = groundTruth[relationName]

        check(groundTruthForRelationship, modelResponseForRelationship, metrics)

print(metrics)
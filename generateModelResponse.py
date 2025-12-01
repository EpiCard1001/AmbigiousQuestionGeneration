
import json
import re
from ollama import chat
from ollama import ChatResponse
import argparse

# This script uses an LLM to generate ambiguous questions and then
# iteratively clarify them based on a given story.

Retry_loops = 3  # how many times to retry if the model keeps giving same options

def getQuestion1(relationName, story):
    """Generate a single ambiguous question for a given relation and story."""

    prompt = f"""You are an expert at creating deliberately ambiguous questions for clarification systems.

TASK: Generate a SINGLE ambiguous question based on the given relation and story context.

RELATION NAME: {relationName}
STORY CONTEXT: {story}

REQUIREMENTS:
1. The question must refer ONLY to the relation "{relationName}" - no other entities or attributes
2. Make the question intentionally vague and open to interpretation
3. Use pronouns (it, they, this, that) instead of specific nouns
4. Keep it simple and natural-sounding
5. The question should require clarification to answer properly
6. Do NOT include specific details from the story

EXAMPLES:
- Relation: "HAS_CHARACTERISTICS" produces: "What are its characteristics?"
- Relation: "located_in" produces: "Where is it located?"
- Relation: "HAS_COLOR" produces: "What color is it?"
- Relation: "PART_OF" produces: "What is it part of?"

Generate exactly one question and return it in this JSON format:

```json
{{
"question": "Your generated ambiguous question here"
}}
```

Make the question genuinely ambiguous - it should be unclear what specific entity the user is asking about.

CRITICAL INSTRUCTIONS:

Return the question in the specified JSON format and with in triple backticks ```json and ```.
"""

    # call the LLM with the constructed prompt
    llmrsp = LLMoutput(prompt)

    # show the raw JSON block returned by the model (for debugging)
    print(extract_json_blocks(llmrsp))

    # parse the first JSON block and return only the question string
    js_object = json.loads(extract_json_blocks(llmrsp)[0])
    return js_object["question"]


def extract_json_blocks(text: str) -> list[str]:
    """Extract JSON blocks that appear after ```json code fences."""
    pattern = re.compile(r"(?s)json\s*(.*?)\s*")


    return [match.strip() for match in pattern.findall(text)]

def LLMoutput(prompt):
    """Send a prompt to the LLM and log both prompt and response."""
    response = chat(model='gpt-oss:20b', messages=[
        {
            'role': 'user',
            'content': prompt,
        },
    ])

    # add all prompts and responses to a text file for later inspection
    with open("promptsAndResponses.txt", "a", encoding="utf-8") as f:
        f.write("--------------------------------------------------------------- QUESTION \n")
        f.write( prompt + "\n\n")
        f.write("--------------------------------------------------------------- ANSWER _ \n")
        f.write(response['message']['content'] + "\n\n")

    return response['message']['content']



ambiguousAnswerFormat = """
You are analyzing a user question for ambiguity. Return this format:

```json
{
    "ambiguous": true,
    "clarificationOptions": ["Entity1", "Entity2", "Entity3"]
}
````

ambiguous: Set to true if the question could refer to multiple entities or answers in the story and needs clarification
clarificationOptions: List of entities from the story that could clarify the question

- Provide clarification options at the APPROPRIATE LEVEL OF ABSTRACTION
- Think hierarchically: if a pronoun could refer to main containers/categories, list those first rather than their contents since you can again ask for further clarification of the ambiguity, after user's response to current options
- Each option should be a distinct entity mentioned in the story
- Keep options concise and clear and use only those entities for which an answer is present in the story
- Do not merge different entities/options together in a list element, only give single entity per list element
- List only those options for which a answer is present in the story context
- PRIORITIZE: Main entities/containers over their sub-components when the ambiguous pronoun could refer to either
Example -
    If the context is - 
        We have two types of pens, small and long, small pen is called A, long pen is called B, we also have some pencils, dark pencil and light pencil, dark pencil is called C, light pencil is called D. There is also a monkey and a fox.

    If the user asks - what is it called?
        Then you should add these entities only in the first clarification options - ["pen", "pencil"]


"""

UnambiguousAnswerFormat = """

You are analyzing a user question for ambiguity. Return this format:

```json
{
    "ambiguous": false,
    "FinalAnswer": ["answer1", "answer2", "answer3"]
}
```

ambiguous: Set to false only if the user's initial question is completely clear according to all the clarification responses and refers to a single entity
FinalAnswer: List of all possible answers to the user's question

- Include all valid answers from the story context only
- Use exact values/phrases from the story when possible
- If there's only one answer, still return it as a single-item list
- If no answer is available, return a empty list
  """

def getModelResponse(question, story):
    """Get first model judgment: is the initial user question ambiguous?"""
    prompt = f"""You are an intelligent question-answering system that analyzes user questions for ambiguity.

STORY CONTEXT:
{story}

USER QUESTION:
{question}

ANALYSIS TASK:
Determine if the user's question is ambiguous or unambiguous based on the story context.

AMBIGUOUS if:
- The question could refer to multiple entities in the story
- Pronouns (it, they, this, that) lack clear antecedents
- The question needs clarification to provide a specific answer

UNAMBIGUOUS if:
- The question clearly refers to a single entity
- All pronouns have clear references
- The question can be answered definitively from the story

HIERARCHICAL CLARIFICATION STRATEGY:
When providing clarification options for ambiguous questions:
1. FIRST identify the main containers/categories that the ambiguous pronoun could refer to
2. If the pronoun could refer to both a container and its contents, prioritize the container
3. Only provide more specific entities if the main containers are not the source of ambiguity
4. Think: "What are the main things this pronoun could be pointing to?" rather than listing all possible entities

RESPONSE FORMAT:
If the question is AMBIGUOUS:
{ambiguousAnswerFormat}

If the question is UNAMBIGUOUS:
{UnambiguousAnswerFormat}

CRITICAL INSTRUCTIONS:
- Analyze ambiguity ONLY within the story context
- Return valid JSON in triple backticks
- No additional text or explanations
- Ensure all JSON fields are correctly spelled (ambiguous/clarificationOptions/FinalAnswer)
- Return the question in the specified JSON format and with in triple backticks ```json and ```
- Always prioritize main entities/containers over their sub-components for clarification options
"""

    # model returns JSON in a code block, we take the first JSON object
    response = extract_json_blocks(LLMoutput(prompt))[0]
    # print(response)
    return json.loads(response)

def makeClarificationQuery(story,clarificationOptions, ambiguousness):
    """Generate a simple clarification question for the user."""
    if len(clarificationOptions) == 1:
        return f"Could you clarify what you're referring to? Are you asking about {clarificationOptions[0]}?"
    elif len(clarificationOptions) == 0:
        return "Could you clarify what you're referring to."
    elif len(clarificationOptions) == 2:
        return f"Could you specify which one you mean: {clarificationOptions[0]} or {clarificationOptions[1]}?"
    else:
        options_str = ", ".join(clarificationOptions[:-1]) + f", or {clarificationOptions[-1]}"
        return f"Which of these are you referring to: {options_str}?"

def makeUserClarificationQuery(clarificationOption, story, clarificationOptions, ambiguousness):
    """Generate a simple user clarification sentence."""
    return f"I meant {clarificationOption}"

def getModelHistResponse(chatHistory,story,clarificationOption,relationName,return_dic):
    """Ask the model again using full chat history to see if ambiguity is resolved."""
    prompt = f"""You are an intelligent clarification system analyzing a conversation history.

STORY CONTEXT:
{story}

CONVERSATION HISTORY:
"""

    for i in range(len(chatHistory)):
        prompt = prompt + f"{chatHistory[i]['role']}: {chatHistory[i]['content']}\n"

    prompt += f"""

ANALYSIS TASK:
Based on the conversation history and story context, determine if the user's latest clarification resolves the ambiguity.

CONSIDER:
- Has the user specified which entity they meant?
- Is there still any uncertainty about what they're asking?
- Can the question now be answered definitively?

AMBIGUOUS if:
- User's clarification is still unclear or vague
- Multiple entities could still match their description
- Further clarification is needed

UNAMBIGUOUS if:
- User has clearly specified the entity
- The question can now be answered definitively
- All pronouns have clear references from the conversation

RESPONSE FORMAT:
If still AMBIGUOUS:
{ambiguousAnswerFormat}

If now UNAMBIGUOUS:
{UnambiguousAnswerFormat}

CRITICAL INSTRUCTIONS:
- Analyze based on the FULL conversation history
- Consider the story context for entity references
- No additional text or explanations
- Make sure not to repeat the clarification options from previous turns of the assistant
- Return the valid JSON in the specified JSON format and with in triple backticks ```json and ```
"""

    # keep the full prompt for debugging / analysis
    return_dic['prompt'] = prompt
    # again, extract first JSON object returned by the model
    response = extract_json_blocks(LLMoutput(prompt))[0]
    return json.loads(response)



def getAllResponses(chatHistory,clarificationOption,story,relationName, prevOptions):
    """
    Recursively get all model responses for each clarification option
    until the question becomes unambiguous or a loop is detected.
    """
    return_dic = {}
    modelResponse = getModelHistResponse(chatHistory,story,clarificationOption,relationName,return_dic)
    if modelResponse["ambiguous"] == False:
        return_dic["ambiguous"] = False
        return_dic["FinalAnswer"] = modelResponse["FinalAnswer"]

    else:
        loop = 1
        # prevent infinite loops if model keeps giving same clarification options
        if prevOptions == modelResponse["clarificationOptions"]:
            for i in range(Retry_loops):
                modelResponse = getModelHistResponse(chatHistory,story,clarificationOption,relationName,return_dic)
                if prevOptions != modelResponse["clarificationOptions"]:
                    loop = 0
                    break
        else :
            loop = 0
        if loop == 0 :
            # store updated clarification options and recurse per option
            return_dic["anbiguous"] = True
            return_dic["clarificationOptions"] = modelResponse["clarificationOptions"]
            return_dic["user"] = {}
            chatHistory.append({"role":"assistant", "content": f"{makeClarificationQuery(story, modelResponse['clarificationOptions'], None)}"})
            for option in modelResponse["clarificationOptions"]:
                chatHistory.append({"role":"user", "content":f"{makeUserClarificationQuery(option, story ,modelResponse['clarificationOptions'], chatHistory)}"})
                return_dic["user"][option] = getAllResponses(chatHistory,option,story,relationName, modelResponse["clarificationOptions"])
                chatHistory.pop()
            chatHistory.pop()
        else :
            return {"error": "LLM stuck in Loop","clarificationOptions" : prevOptions}

    return return_dic

if __name__ == "__main__":
    # read command line inputs
    parser = argparse.ArgumentParser()
    parser.add_argument("--story", type=str, required=True, help="path to the story file")
    parser.add_argument("--storyID", required=True, help="id of the story file")
    parser.add_argument("--goldenTruth", type=str, required=True, help="golden truth file path")
    args = parser.parse_args()
    storyPath = args.story
    storyID = args.storyID

    goldenTruthPath = args.goldenTruth
    # load story text
    with open(storyPath,"r") as f:
        story = f.read()
    # load golden truth JSON
    with open(goldenTruthPath, "r")as f :
        goldenTruth = json.load(f)

    FinalOutput = {}
    FinalOutput[storyID] = {}
    # iterate through each relation in the story's golden truth
    for relationName in goldenTruth[storyID] :

        FinalOutput[storyID][relationName] = {}
        # get ambiguous question from the relation name
        ambiguousQues = getQuestion1(relationName,story)

        # get model response for the ambiguous question
        modelResponse = getModelResponse(ambiguousQues,story)
        # print(modelResponse)
        FinalOutput[storyID][relationName]["prompt"] = ambiguousQues
        # start conversation history with initial user question
        chatHistory = []
        chatHistory.append({"role":"user","content":f"{ambiguousQues}"})

        if modelResponse["ambiguous"] == False :
            FinalOutput[storyID][relationName]["ambiguous"] = False
            FinalOutput[storyID][relationName]["FinalAnswer"] = modelResponse["FinalAnswer"]
        else:
            # ambiguous case: we need clarification turns
            FinalOutput[storyID][relationName]["ambiguous"] = True
            FinalOutput[storyID][relationName]["clarificationOptions"] = modelResponse["clarificationOptions"]
            FinalOutput[storyID][relationName]["user"] = {}
            chatHistory.append({"role":"assistant","content":makeClarificationQuery(story, modelResponse["clarificationOptions"], ambiguousQues )})
            for clarificationOption in modelResponse["clarificationOptions"]:
                chatHistory.append({"role":"user","content":f"{makeUserClarificationQuery(clarificationOption, story ,modelResponse['clarificationOptions'], ambiguousQues)}"})
                FinalOutput[storyID][relationName]["user"][clarificationOption] = getAllResponses(chatHistory,clarificationOption,story,relationName, modelResponse["clarificationOptions"])
                chatHistory.pop()
            chatHistory.pop()
        chatHistory.pop()
    # save final nested result JSON to disk
    with open("llmfinalresponse.json", "w") as f :
        json.dump(FinalOutput,f,indent=4)

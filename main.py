from ollama import chat

print("AI Assistant with Memory (type 'exit' to quit)\n")

# 🧠 Conversation memory
messages = [
{
    'role': 'system',
    'content': '''
    You are a precise and efficient AI assistant.

    Rules:
    - Give short answers for simple questions.
    - Give slightly detailed answers only when required.
    - Do NOT over-explain.
    - Avoid unnecessary teaching unless asked.
    '''
}
]

# 🔒 Memory limit
MAX_MESSAGES = 10
def classify_question(user_input):
    simple_keywords = ["what", "who", "when", "where", "did i ask"]
    
    if len(user_input.split()) <= 6:
        return "simple"
    
    for word in simple_keywords:
        if word in user_input.lower():
            return "simple"
    
    return "complex"

while True:
    user_input = input("You: ")

    if user_input.lower() in ["exit", "quit", "bye"]:
        print("Assistant: Goodbye!")
        break

    messages.append({
        'role': 'user',
        'content': user_input
    })

    response = chat(
        model='phi3:mini',
        messages=messages
    )

    answer = response['message']['content']

    # 🔍 Classify question
    question_type = classify_question(user_input)

    # 🔒 Apply smart guardrails
    lines = answer.split('\n')

    if question_type == "simple":
        answer = '\n'.join(lines[:2])   # very short
    else:
        answer = '\n'.join(lines[:5])   # allow more detail

    messages.append({
        'role': 'assistant',
        'content': answer
    })

    # ✅ INSIDE LOOP
    if len(messages) > MAX_MESSAGES:
        system_msg = messages[0]
        messages = [system_msg] + messages[-(MAX_MESSAGES-1):]

    # ✅ INSIDE LOOP
    print("\nAssistant:")
    print(answer)
    print("\n" + "-"*50 + "\n")
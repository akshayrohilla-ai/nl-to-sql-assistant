from ollama import chat

print("Natural Language to SQL Assistant (type exit to quit)\n")

# Schema definition (VERY IMPORTANT)
schema = """
Table: vm_data

Columns:
vm_name
owner
department
environment
status
location
vcenter
cpu
memory
"""

while True:

    user_input = input("Ask: ")

    if user_input.lower() == "exit":
        break

    response = chat(
        model='phi3:mini',
        messages=[
            {
                'role':'system',
                'content': f'''
You are a SQL generator.

Use ONLY this schema:

{schema}

Rules:
Use only tables and columns explicitly listed.
Never invent schema objects.
If user asks for anything outside schema,
respond exactly:
I don't know.
'''
            },
            {
                'role':'user',
                'content': user_input
            }
        ]
    )

    sql = response['message']['content']
    allowed_terms = [
    "vm_data","vm_name","owner","department",
    "environment","status","location",
    "vcenter","cpu","memory",
    "select","from","where","and","or","*"
    ]

    tokens = (
    sql.lower()
       .replace(","," ")
       .replace(";"," ")
       .split()
        )

    unknown_tokens = [
    t for t in tokens
    if t.isalpha() and t not in allowed_terms
    ]

    if unknown_tokens:
     sql = "I don't know."

    print("\nGenerated SQL:\n")
    print(sql)
    print("\n"+"-"*50+"\n")
from ollama import chat
import psycopg2
import os

print("NL → SQL Assistant with DB Execution (type exit to quit)\n")

# ----------------------------
# DB CONNECTION
# ----------------------------
conn = psycopg2.connect(
    host="localhost",
    database="helix_vm_data",
    user="postgres",
    password=os.getenv("DB_PASSWORD"),
    port="5432"
)

cursor = conn.cursor()

# ----------------------------
# VALID COLUMNS
# ----------------------------
valid_columns = [
    "bu","location","vm","cmdb_ownership","cpus","memory",
    "total_disk_capacity_mib","cluster","dedicated_vs_shared",
    "host","os_config_file","os_vmware_tools","vcenter",
    "hypervisor","person_cost_center_desc","person_cost_center_code",
    "hcodata_vm","hcodata_cluster","hcodata_host","hcodata_vcenter",
    "hcodata_vcpus","hcodata_cpu_util_percent","hcodata_cpu_ready_percent",
    "hcodata_real_memory_gb","hcodata_memory_util_percent",
    "hcodata_memory_consumed_gb","hcodata_memory_swap_rate_mb_per_s",
    "hcodata_datastore_util_percent",
    "hcodata_datastore_provisioned_capacity_gb",
    "hcodata_datastore_used_gb","hcodata_io_rate_mb_per_s",
    "hcodata_network_rate_mbit_per_s",
    "status"
]

# ----------------------------
# SCHEMA (for LLM)
# ----------------------------
schema = """
Table: vm_data

Columns:
bu
location
vm
cmdb_ownership
cpus
memory
total_disk_capacity_mib
cluster
dedicated_vs_shared
host
os_config_file
os_vmware_tools
vcenter
hypervisor
person_cost_center_desc
person_cost_center_code
hcodata_vm
hcodata_cluster
hcodata_host
hcodata_vcenter
hcodata_vcpus
hcodata_cpu_util_percent
hcodata_cpu_ready_percent
hcodata_real_memory_gb
hcodata_memory_util_percent
hcodata_memory_consumed_gb
hcodata_memory_swap_rate_mb_per_s
hcodata_datastore_util_percent
hcodata_datastore_provisioned_capacity_gb
hcodata_datastore_used_gb
hcodata_io_rate_mb_per_s
hcodata_network_rate_mbit_per_s
status
"""

while True:

    user_input = input("Ask: ")

    if user_input.lower() == "exit":
        break

    print("\n⏳ Generating SQL... please wait...")

    # ----------------------------
    # LLM CALL
    # ----------------------------
    response = chat(
        model='phi3:mini',
        messages=[
            {
                'role': 'system',
                'content': f'''
You are a SQL generator.

Use ONLY this schema:

{schema}

Rules:
- Return only SQL.
- No explanation.
- Use valid PostgreSQL syntax.
- Never invent tables or columns.

IMPORTANT:
- For multiple values like "Austin and Pune":
  use location IN ('Austin','Pune')
  or OR conditions.
- For filtering, use WHERE.
- For counts, use COUNT(*)
- For sorting, use ORDER BY.
- For "top N", use ORDER BY + LIMIT.

If the request cannot be answered using the schema, respond:
I don't know.
'''
            },
            {
                'role': 'user',
                'content': user_input
            }
        ]
    )

    sql = response['message']['content']

    # ----------------------------
    # CLEAN + EXTRACT SQL (CRITICAL)
    # ----------------------------
    sql = sql.replace("```sql", "").replace("```", "").strip()

    # Keep only first SQL statement
    if ";" in sql:
        sql = sql.split(";")[0] + ";"

    print("\nDEBUG - Generated SQL:")
    print(sql)

    sql_lower = sql.lower()

    # ----------------------------
    # VALIDATION
    # ----------------------------
    invalid_terms = ["employees", "salary", "department_id"]

    if any(term in sql_lower for term in invalid_terms):
        print("\nAssistant:")
        print("I don't know.")
        print("\n" + "-"*50 + "\n")
        continue

    if "vm_data" not in sql_lower:
        print("\nAssistant:")
        print("I don't know.")
        print("\n" + "-"*50 + "\n")
        continue

    # ----------------------------
    # TOKEN CLEANING
    # ----------------------------
    words = (
        sql_lower
        .replace(",", " ")
        .replace(";", " ")
        .replace("(", " ")
        .replace(")", " ")
        .replace("=", " ")
        .replace(">", " ")
        .replace("<", " ")
        .replace("'", " ")
        .split()
    )

    sql_keywords = [
        "select","from","where","and","or","limit",
        "count","group","by","order","desc","asc",
        "*","as","in"
    ]

    invalid_columns = [
        w for w in words
        if (
            w not in valid_columns
            and w not in sql_keywords
            and w != "vm_data"
            and not w.isdigit()
        )
    ]

    if invalid_columns:
        print("\nAssistant:")
        print("I don't know.")
        print("\n" + "-"*50 + "\n")
        continue

    # ----------------------------
    # ENSURE LIMIT
    # ----------------------------
    if "limit" not in sql_lower:
        sql = sql.strip().rstrip(";") + " LIMIT 50;"

    # ----------------------------
    # EXECUTE SQL
    # ----------------------------
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()

        print("\nFormatted Results:\n")

        columns = [desc[0] for desc in cursor.description]

        for row in rows[:5]:
            record = dict(zip(columns, row))
            print(record)

        print("\n" + "-"*50 + "\n")

    except Exception as e:
        print("\nExecution Error:")
        print(e)
        print("\n" + "-"*50 + "\n")
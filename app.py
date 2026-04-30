import streamlit as st
from ollama import chat
import psycopg2
import os
import pandas as pd

st.set_page_config(page_title="AI VM Analytics Assistant", layout="wide")

# ----------------------------
# UI HEADER
# ----------------------------
st.title("🚀 AI-Powered VM Analytics Assistant")
st.write("Query infrastructure data using natural language.")

st.markdown("### 💡 Try these queries:")
st.markdown("""
- Count all VMs  
- Show VMs in Pune  
- Count VMs with CPU usage > 80  
- Show top 5 VMs by memory  
""")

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
# SESSION MEMORY
# ----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# ----------------------------
# DISPLAY CHAT HISTORY
# ----------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ----------------------------
# USER INPUT
# ----------------------------
user_input = st.chat_input("Ask something about your VM data...")

if user_input:

    st.session_state.messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):

        with st.spinner("Generating SQL..."):

            # ----------------------------
            # MAIN LLM CALL
            # ----------------------------
            response = chat(
                model='phi3:mini',
                messages=[
                    {
                        'role': 'system',
                        'content': '''
You are a SQL generator.

Use table: vm_data

IMPORTANT COLUMN MAPPINGS:
- CPU usage → hcodata_cpu_util_percent
- CPU → hcodata_cpu_util_percent
- CPU count → cpus
- Memory → memory
- VM name → vm
- Location → location
- Status → status

STRICT RULES:
- Use ONLY these exact column names:
  vm, location, status, cpus, memory, hcodata_cpu_util_percent
- NEVER create new column names like "Total Memory"
- NEVER use spaces in column names

QUERY RULES:
- For "top N", use:
  ORDER BY memory DESC LIMIT N
- For counts:
  COUNT(*)
- For filtering:
  WHERE conditions

Return only SQL.

If unsure, say:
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
            sql = sql.replace("```sql", "").replace("```", "").strip()

            if ";" in sql:
                sql = sql.split(";")[0] + ";"

        # ----------------------------
        # VALIDATION
        # ----------------------------
        if "vm_data" not in sql.lower():
            st.error("I don't know.")
            st.session_state.messages.append({
                "role": "assistant",
                "content": "I don't know."
            })

        else:
            try:
                # Add LIMIT safety
                if "limit" not in sql.lower():
                    sql = sql.strip().rstrip(";") + " LIMIT 50;"

                cursor.execute(sql)
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]

                df = pd.DataFrame(rows, columns=columns)

                st.success(f"Returned {len(df)} rows")

                with st.expander("View SQL"):
                    st.code(sql, language="sql")

                st.dataframe(df)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": f"Returned {len(df)} rows"
                })

            except Exception as e:

                # ----------------------------
                # 🔥 RETRY FIX (CRITICAL)
                # ----------------------------
                try:
                    st.warning("Fixing query...")

                    retry = chat(
                        model='phi3:mini',
                        messages=[
                            {
                                'role': 'system',
                                'content': '''
Fix the SQL query.

Use ONLY these columns:
vm, location, status, cpus, memory, hcodata_cpu_util_percent

Return only corrected SQL.
'''
                            },
                            {
                                'role': 'user',
                                'content': sql
                            }
                        ]
                    )

                    fixed_sql = retry['message']['content']
                    fixed_sql = fixed_sql.replace("```sql", "").replace("```", "").strip()

                    if ";" in fixed_sql:
                        fixed_sql = fixed_sql.split(";")[0] + ";"

                    if "limit" not in fixed_sql.lower():
                        fixed_sql = fixed_sql.strip().rstrip(";") + " LIMIT 50;"

                    cursor.execute(fixed_sql)
                    rows = cursor.fetchall()
                    columns = [desc[0] for desc in cursor.description]

                    df = pd.DataFrame(rows, columns=columns)

                    st.success("Fixed and returned results")

                    with st.expander("View Fixed SQL"):
                        st.code(fixed_sql, language="sql")

                    st.dataframe(df)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": "Returned results after fixing query"
                    })

                except Exception as final_error:
                    st.error(f"Error: {final_error}")
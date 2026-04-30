# 🚀 AI-Powered VM Analytics Assistant

An AI-powered assistant that allows users to query infrastructure VM data using natural language.

---

## 🔍 Problem

Infrastructure and cloud data is typically stored in databases and requires SQL knowledge to query.

Non-technical users (operations, finance, managers) cannot easily extract insights from this data.

---

## 💡 Solution

This project builds an AI assistant that:

- Converts natural language → SQL queries  
- Executes queries on a PostgreSQL database  
- Returns results in a user-friendly UI  

---

## ⚙️ Features

- 🧠 Natural Language → SQL conversion using LLM (Ollama - Phi3)
- 🛡️ Guardrails to prevent invalid or hallucinated queries
- 🔁 Retry mechanism to fix incorrect SQL automatically
- 💬 Chat-based UI using Streamlit
- 📊 Real-time data retrieval from PostgreSQL
- 🎯 Column mapping to improve query accuracy

---

## 💬 Example Queries

- Count all VMs  
- Show VMs in Pune  
- Count VMs with CPU usage > 80  
- Show top 5 VMs by memory  

---

## 🛠️ Tech Stack

- Python  
- Streamlit  
- PostgreSQL  
- Ollama (Local LLM - Phi3)  

---

## 🧠 Architecture

User → LLM → SQL Generation → Validation → DB Execution → Results UI

---

## ⚠️ Limitations

- Depends on LLM accuracy (small models may fail on complex queries)
- Single-table support (vm_data)
- Basic validation (not full SQL parsing)

---

## 🚀 How to Run

```bash
pip install -r requirements.txt
streamlit run app.py
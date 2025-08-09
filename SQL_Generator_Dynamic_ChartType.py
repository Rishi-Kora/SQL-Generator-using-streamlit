import streamlit as st
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import os
import re
from openai import OpenAI
from dotenv import load_dotenv

# --- Load environment variables ---
load_dotenv("key.env")
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# --- SQL Generator ---
def generate_sql_query(nl_query):
    base_prompt = (
    "You are a helpful SQL assistant. Return only a valid SQLite SQL query. "
    "Do not include explanations or comments. The database has the following tables:\n\n"
    "1. employees (employee_id, name, department_id)\n"
    "2. department (department_id, department_name)\n"
    "3. designation (employee_id, title, level)\n"
    "4. salary (employee_id, base_salary, bonus)\n\n"
    "Use appropriate JOINs when information is spread across tables. "
    "For example, if the user asks for department names or job titles, you must join with the 'department' or 'designation' tables respectively. "
    "If salary information is requested, use the 'salary' table and calculate total compensation as base_salary + bonus if needed. "
    "Only return the final SQL query."
)


    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": base_prompt},
            {"role": "user", "content": nl_query}
        ],
        temperature=0,
        max_tokens=300
    )

    full_response = response.choices[0].message.content.strip()
    sql_match = re.findall(r"(?i)(SELECT[\s\S]+?;)", full_response)
    return sql_match[0] if sql_match else full_response

# --- SQL Executor ---
def run_sql_query(db_path, sql_query):
    conn = sqlite3.connect(db_path)
    try:
        df = pd.read_sql_query(sql_query, conn)
        return df, None
    except Exception as e:
        return pd.DataFrame(), str(e)
    finally:
        conn.close()

# --- Streamlit UI ---
st.set_page_config(page_title="Natural Language to SQL with Join")
st.title("🧠 Ask in English → Get SQL + Table or Chart (Auto-Join Supported)")

db_path = "employees.db"  # Use your actual DB file

nl_query = st.text_input("Ask your question in English (e.g., show chart of employees by department name)")

if nl_query:
    sql_query = generate_sql_query(nl_query)
    st.markdown("### 🧾 Generated SQL")
    st.code(sql_query, language="sql")

    df_result, error = run_sql_query(db_path, sql_query)

    if error:
        st.error(f"❌ SQL Execution Error: {error}")
    elif df_result.empty:
        st.warning("⚠️ No data returned.")
    elif "chart" in nl_query.lower():
        st.markdown("### 📊 Chart Output")
        columns = df_result.columns.tolist()
        if len(columns) < 2:
            st.warning("Need at least 2 columns to create a chart.")
        else:
            x_axis = st.selectbox("Select X-axis", columns, index=0)
            numeric_cols = df_result.select_dtypes(include='number').columns.tolist()
            if not numeric_cols:
                st.warning("❗ No numeric columns available for Y-axis plotting.")
            else:
                y_axis = st.selectbox("Select Y-axis (numeric)", numeric_cols, index=0)
                chart_type = st.selectbox("Choose chart type", ["Bar Chart", "Line Chart", "Pie Chart"])

                try:
                    df_result[y_axis] = pd.to_numeric(df_result[y_axis], errors='coerce')
                    df_plot = df_result.dropna(subset=[y_axis])

                    if df_plot.empty:
                        st.warning("❗ The selected Y-axis column has no valid numeric values.")
                    else:
                        fig, ax = plt.subplots()
                        if chart_type == "Bar Chart":
                            df_plot.plot(kind="bar", x=x_axis, y=y_axis, ax=ax, legend=False)
                            st.pyplot(fig)
                        elif chart_type == "Line Chart":
                            df_plot.plot(kind="line", x=x_axis, y=y_axis, ax=ax, marker='o', legend=False)
                            st.pyplot(fig)
                        elif chart_type == "Pie Chart":
                            if df_plot[x_axis].duplicated().any():
                                st.warning("Pie chart requires unique X-axis values. Remove duplicates or choose another chart type.")
                            else:
                                df_plot.set_index(x_axis)[y_axis].plot(kind="pie", autopct='%1.1f%%', ax=ax)
                                ax.set_ylabel("")  # Hide y-label for pie
                                st.pyplot(fig)
                except Exception as e:
                    st.error(f"Error while plotting: {e}")
                except Exception as e:
                    st.error(f"Error while plotting: {e}")
    else:
        st.markdown("### 📋 Output Table")
        st.dataframe(df_result)

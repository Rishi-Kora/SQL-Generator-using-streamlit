# SQL-Generator-using-streamlit
This Streamlit application converts **natural language questions** into valid **SQLite SQL queries** using an OpenAI model, executes them on a local database, and dynamically displays the results as **tables** or **charts**.

## 🚀 Features
- **Natural Language to SQL**: Converts plain English queries into fully-formed SQL statements.
- **Auto-Join Intelligence**: Automatically uses appropriate JOINs based on the database schema.
- **SQLite Execution**: Runs the generated queries directly on your local SQLite database.
- **Dynamic Charting**: If your query requests a chart, the app lets you choose chart types and axes dynamically.
- **Error Handling**: Displays warnings for invalid SQL or missing data.
- **Interactive UI**: Built with Streamlit for a smooth, browser-based interface.

## 🛠 How It Works
1. User enters a query in plain English (e.g., *"Show chart of employees by department name"*).
2. The app sends the query to an **OpenAI model** with a schema-aware system prompt.
3. The model returns a **valid SQL query** (no explanations, just SQL).
4. The app runs the query on the SQLite database.
5. Results are displayed as:
   - A **table** (default)
   - A **chart** (if requested by the user)
6. Chart options (axes selection, type) are shown when applicable.

## Contact
Feel free to open an issue or reach out to me at **[korarishi@gmail.com](mailto:korarishi@gmail.com)**.

## License
This project is licensed under the **MIT License**. See [LICENSE](./LICENSE) for details.


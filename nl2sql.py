"""Natural-language-to-SQL assistant: question -> Claude -> read-only SQL -> Pandas result."""
import os
import re
import sqlite3
import sys
import pandas as pd

DB = "sales.db"
MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")


def get_schema(con):
    rows = con.execute("SELECT name, sql FROM sqlite_master WHERE type='table'").fetchall()
    return "\n".join(sql for _, sql in rows)


def is_safe(sql: str) -> bool:
    """Allow a single read-only SELECT/WITH statement only."""
    s = sql.strip().rstrip(";")
    if ";" in s:
        return False
    if not re.match(r"(?is)^\s*(select|with)\b", s):
        return False
    return not re.search(r"(?i)\b(insert|update|delete|drop|alter|create|attach|pragma|replace)\b", s)


def ask_llm(question: str, schema: str) -> str:
    import anthropic  # pip install anthropic; needs ANTHROPIC_API_KEY env var
    client = anthropic.Anthropic()
    system = ("You translate business questions into a single SQLite SELECT query. "
              "Use only the tables/columns in the schema. Return ONLY the SQL, no explanation, no markdown.\n\n"
              f"Schema:\n{schema}")
    msg = client.messages.create(model=MODEL, max_tokens=500, system=system,
                                 messages=[{"role": "user", "content": question}])
    sql = msg.content[0].text.strip()
    return re.sub(r"^```(?:sql)?|```$", "", sql, flags=re.I | re.M).strip()


def answer(question: str):
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)  # read-only connection
    sql = ask_llm(question, get_schema(con))
    if not is_safe(sql):
        raise ValueError(f"Blocked unsafe SQL: {sql}")
    return sql, pd.read_sql_query(sql, con)


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "Top 5 products by revenue"
    sql, df = answer(q)
    print("SQL:\n", sql, "\n")
    print(df.to_string(index=False))

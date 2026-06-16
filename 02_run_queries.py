"""
02_run_queries.py
------------------
Runs every query in sql/02_analysis_queries.sql against hr_attrition.db
and prints results. Used to verify the schema/queries work and to
produce a quick console "results pack" for documentation/screenshots.
"""

import sqlite3
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "hr_attrition.db")
SQL_PATH = os.path.join(BASE_DIR, "sql", "02_analysis_queries.sql")

def split_queries(sql_text):
    """Split the file into (comment_title, query) blocks based on
    the '-- N. TITLE' comment headers."""
    blocks = re.split(r"\n\n\n", sql_text)
    queries = []
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        # extract title from first comment line that starts with -- N.
        title_match = re.search(r"--\s*(\d+\.\s*.+)", block)
        title = title_match.group(1).strip() if title_match else "Query"
        # remove comment lines
        sql = "\n".join(l for l in block.splitlines() if not l.strip().startswith("--"))
        sql = sql.strip()
        if sql:
            queries.append((title, sql))
    return queries

def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    with open(SQL_PATH) as f:
        sql_text = f.read()

    queries = split_queries(sql_text)
    print(f"Found {len(queries)} queries\n")

    for title, sql in queries:
        print("=" * 70)
        print(title)
        print("=" * 70)
        try:
            cur.execute(sql)
            cols = [d[0] for d in cur.description]
            rows = cur.fetchall()
            print(" | ".join(cols))
            for r in rows[:10]:
                print(" | ".join(str(v) for v in r))
            if len(rows) > 10:
                print(f"... ({len(rows)} rows total)")
        except Exception as ex:
            print(f"ERROR: {ex}")
        print()

    conn.close()

if __name__ == "__main__":
    main()

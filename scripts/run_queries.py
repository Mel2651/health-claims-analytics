import sqlite3

#create and connect db
con = sqlite3.connect("health_claims.db")
cur = con.cursor()

# Read the SQL file 
with open('sql/analysis_queries.sql', 'r', encoding='utf-8') as f:
    sql_content = f.read()

# Split SQL statements
sql_commands = sql_content.split(';')

# Execute each statement
for cmd in sql_commands:
    cmd = cmd.strip()
    if cmd:  # Skip empty statements
        try:
            rows= cur.execute(cmd).fetchall()
            if rows:
                names = [col[0] for col in cur.description]
                print(" | ".join(f"{name:<24}" for name in names))
                print("-" * (27 * len(names)))
            for row in rows:
                print(" | ".join(f"{str(value):<24}" for value in row))
            
            print()
        except Exception as e:
            print(f"Error : {e}")


#close connection
con.close()
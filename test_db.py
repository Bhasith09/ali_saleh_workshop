import MySQLdb

try:
    conn = MySQLdb.connect(
        host='localhost',
        user='root',
        passwd='Bhasith#2003',
        db='bhasith'
    )
    print("✅ Connection successful!")
    conn.close()
except Exception as e:
    print(f"❌ Connection failed: {e}")
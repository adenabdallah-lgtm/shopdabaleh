import psycopg2

try:
    conn = psycopg2.connect(
        dbname="ecommerce_db",
        user="ecommerce_user",
        password="einguella1@G",
        host="localhost",
        port="5432"
    )
    print("✅ Connexion réussie à PostgreSQL !")
    conn.close()
except Exception as e:
    print("❌ Erreur de connexion :", e)

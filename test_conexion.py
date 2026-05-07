from db import get_connection

conn = get_connection()
if conn:
    print("✅ Conectado a wordmaster_db")
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM estudiante")
    total = cursor.fetchone()[0]
    print(f"Estudiantes registrados: {total}")
    cursor.close()
    conn.close()
else:
    print("❌ No se pudo conectar")
from database import get_connection

@app.post def registrar_estudiante(nombres, apellidos, fecha_nac=None, genero=None, id_grado=None, observaciones=None):
    conn = get_connection()
    if not conn:
        return False
    cursor = conn.cursor()
    sql = """
        INSERT INTO estudiante (Nombres, Apellidos, FechaNacimiento, Genero, idGrado, Observaciones)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    try:
        cursor.execute(sql, (nombres, apellidos, fecha_nac, genero, id_grado, observaciones))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

        
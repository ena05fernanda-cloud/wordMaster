def listar_ejercicios():
    conn = get_connection()  # pyright: ignore[reportUndefinedVariable]
    cursor = conn.cursor(dictionary=True)
    sql = """
        SELECT e.idEjercicio, n.NombreNivel, e.TipoEjercicio, e.Pregunta,
               e.Explicacion, e.Imagen, e.RespuestaCorrecta,
               e.Dificultad, e.Puntaje, e.Activo
        FROM ejercicio e
        INNER JOIN nivel n ON n.idNivel = e.idNivel
        ORDER BY n.OrdenNivel, e.idEjercicio
    """
    cursor.execute(sql)
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

def registrar_ejercicio(id_nivel, tipo, pregunta, respuesta_correcta,
                        respuesta_incorrecta1, respuesta_incorrecta2,
                        explicacion=None, imagen=None,
                        dificultad=None, puntaje=10, activo=1):
    conn = get_connection() # pyright: ignore[reportUndefinedVariable]
    cursor = conn.cursor()
    sql = """
        INSERT INTO ejercicio
        (idNivel, TipoEjercicio, Pregunta, RespuestaCorrecta,
         RespuestaIncorrecta1, RespuestaIncorrecta2, Explicacion,
         Imagen, Dificultad, Puntaje, Activo)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    try:
        cursor.execute(sql, (id_nivel, tipo, pregunta, respuesta_correcta,
                             respuesta_incorrecta1, respuesta_incorrecta2,
                             explicacion, imagen, dificultad, puntaje, activo))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error al registrar: {e}")
        return False
    finally:
        cursor.close()
        conn.close()
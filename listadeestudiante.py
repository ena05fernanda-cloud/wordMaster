from database import get_connection
 
def listar_estudiantes(sort='idEstudiante', direction='DESC'):
    conn = get_connection()
    if not conn:
        return []
    cursor = conn.cursor(dictionary=True)
    # Mapeo de columnas permitidas (evitar inyección)
    columnas = {
        'idEstudiante': 'e.idEstudiante',
        'Nombres': 'e.Nombres',
        'Apellidos': 'e.Apellidos',
        'FechaNacimiento': 'e.FechaNacimiento',
        'Genero': 'e.Genero',
        'NombreGrado': 'g.NombreGrado',
        'Activo': 'e.Activo'
    }
    order_col = columnas.get(sort, 'e.idEstudiante')
    direction = 'ASC' if direction.upper() == 'ASC' else 'DESC'
    sql = f"""
        SELECT e.idEstudiante, e.Nombres, e.Apellidos, e.FechaNacimiento,
               e.Genero, g.NombreGrado, e.Activo, e.FechaRegistro
        FROM estudiante e
        LEFT JOIN grado g ON g.idGrado = e.idGrado
        ORDER BY {order_col} {direction}
    """
    cursor.execute(sql)
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

def listar_estudiantes(sort='idEstudiante', direction='DESC'):
    conn = get_connection()
    if not conn:
        return []
    cursor = conn.cursor(dictionary=True)
    # Mapeo de columnas permitidas (evitar inyección)
    columnas = {
        'idEstudiante': 'e.idEstudiante',
        'Nombres': 'e.Nombres',
        'Apellidos': 'e.Apellidos',
        'FechaNacimiento': 'e.FechaNacimiento',
        'Genero': 'e.Genero',
        'NombreGrado': 'g.NombreGrado',
        'Activo': 'e.Activo'
    }
    order_col = columnas.get(sort, 'e.idEstudiante')
    direction = 'ASC' if direction.upper() == 'ASC' else 'DESC'
    sql = f"""
        SELECT e.idEstudiante, e.Nombres, e.Apellidos, e.FechaNacimiento,
               e.Genero, g.NombreGrado, e.Activo, e.FechaRegistro
        FROM estudiante e
        LEFT JOIN grado g ON g.idGrado = e.idGrado
        ORDER BY {order_col} {direction}
    """
    cursor.execute(sql)
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

from estudiantes import listar_grados, registrar_estudiante

def main():
    print("=== REGISTRO DE ESTUDIANTE (consola) ===\n")
    
    # 1. Mostrar grados disponibles
    grados = listar_grados()
    if grados:
        print("Grados disponibles:")
        for g in grados:
            print(f"  {g['idGrado']} - {g['NombreGrado']}")
    else:
        print("No se encontraron grados. Asegúrate de tener datos en la tabla grado.")
    
    # 2. Solicitar datos al usuario
    nombres = input("Nombres: ").strip()
    apellidos = input("Apellidos: ").strip()
    fecha_nac = input("Fecha de nacimiento (YYYY-MM-DD) [opcional]: ").strip() or None
    genero = input("Género (Masculino/Femenino) [opcional]: ").strip() or None
    id_grado_str = input("ID del grado [opcional]: ").strip()
    id_grado = int(id_grado_str) if id_grado_str.isdigit() else None
    observaciones = input("Observaciones [opcional]: ").strip() or None
    
    # 3. Registrar
    exito, mensaje = registrar_estudiante(nombres, apellidos, fecha_nac, genero, id_grado, observaciones)
    print("\n" + mensaje)
    if exito:
        print("✅ Estudiante guardado correctamente.")
    else:
        print("❌ No se pudo registrar.")

if __name__ == "__main__":
    main()
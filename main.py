from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from typing import List
import random

from database import Base, engine, get_db
from models import Estudiante, Ejercicio, SesionJuego, RespuestaEstudiante, Grado, Nivel

from schemas import (
    EstudianteCreate, EstudianteResponse,
    EjercicioCreate, EjercicioResponse,
    SesionCreate, SesionResponse,
    RespuestaCreate, RespuestaResponse,
    EjercicioPendienteResponse
)

app = FastAPI(
    title="Word Master API",
    description="API para gestión de estudiantes, ejercicios y juego educativo",
    version="1.0.0"
)

# ============================================
# ENDPOINTS DE ESTUDIANTES
# ============================================

@app.post("/estudiantes/", response_model=EstudianteResponse, status_code=status.HTTP_201_CREATED)
async def crear_estudiante(estudiante_in: EstudianteCreate, db: Session = Depends(get_db)):
    """Registra un nuevo estudiante"""
    nuevo_estudiante = Estudiante(**estudiante_in.model_dump())
    db.add(nuevo_estudiante)
    db.commit()
    db.refresh(nuevo_estudiante)
    return nuevo_estudiante

@app.get("/estudiantes/", response_model=List[EstudianteResponse])
async def listar_estudiantes(
    activo: bool = None, 
    skip: int = 0, 
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Lista todos los estudiantes (con filtro opcional por activo)"""
    query = select(Estudiante)
    if activo is not None:
        query = query.where(Estudiante.Activo == activo)
    query = query.offset(skip).limit(limit)
    
    estudiantes = db.execute(query).scalars().all()
    
    # Agregar el nombre del grado manualmente
    for est in estudiantes:
        if est.idGrado:
            grado = db.get(Grado, est.idGrado)
            est.NombreGrado = grado.NombreGrado if grado else None
    return estudiantes

@app.get("/estudiantes/{estudiante_id}", response_model=EstudianteResponse)
async def obtener_estudiante(estudiante_id: int, db: Session = Depends(get_db)):
    """Obtiene un estudiante por su ID"""
    estudiante = db.get(Estudiante, estudiante_id)
    if not estudiante:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")
    
    if estudiante.idGrado:
        grado = db.get(Grado, estudiante.idGrado)
        estudiante.NombreGrado = grado.NombreGrado if grado else None
    return estudiante

# ============================================
# ENDPOINTS DE EJERCICIOS
# ============================================

@app.post("/ejercicios/", response_model=EjercicioResponse, status_code=status.HTTP_201_CREATED)
async def crear_ejercicio(ejercicio_in: EjercicioCreate, db: Session = Depends(get_db)):
    """Registra un nuevo ejercicio"""
    nuevo_ejercicio = Ejercicio(**ejercicio_in.model_dump())
    db.add(nuevo_ejercicio)
    db.commit()
    db.refresh(nuevo_ejercicio)
    return nuevo_ejercicio

@app.get("/ejercicios/", response_model=List[EjercicioResponse])
async def listar_ejercicios(
    activo: bool = True,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Lista todos los ejercicios activos"""
    query = select(Ejercicio).where(Ejercicio.Activo == activo)
    query = query.offset(skip).limit(limit)
    ejercicios = db.execute(query).scalars().all()
    
    # Agregar nombre del nivel
    for ej in ejercicios:
        nivel = db.get(Nivel, ej.idNivel)
        ej.NombreNivel = nivel.NombreNivel if nivel else None
    return ejercicios

@app.get("/ejercicios/{ejercicio_id}", response_model=EjercicioResponse)
async def obtener_ejercicio(ejercicio_id: int, db: Session = Depends(get_db)):
    """Obtiene un ejercicio por ID"""
    ejercicio = db.get(Ejercicio, ejercicio_id)
    if not ejercicio:
        raise HTTPException(status_code=404, detail="Ejercicio no encontrado")
    
    nivel = db.get(Nivel, ejercicio.idNivel)
    ejercicio.NombreNivel = nivel.NombreNivel if nivel else None
    return ejercicio

# ============================================
# ENDPOINTS DEL JUEGO (LÓGICA PRINCIPAL)
# ============================================

@app.post("/sesiones/", response_model=SesionResponse, status_code=status.HTTP_201_CREATED)
async def iniciar_sesion(sesion_in: SesionCreate, db: Session = Depends(get_db)):
    """Inicia una nueva sesión de juego para un estudiante"""
    # Verificar que el estudiante existe
    estudiante = db.get(Estudiante, sesion_in.idEstudiante)
    if not estudiante:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")
    
    nueva_sesion = SesionJuego(
        idEstudiante=sesion_in.idEstudiante,
        EstadoSesion="EN_CURSO"
    )
    db.add(nueva_sesion)
    db.commit()
    db.refresh(nueva_sesion)
    
    # Agregar nombre para respuesta
    nueva_sesion.NombreEstudiante = f"{estudiante.Nombres} {estudiante.Apellidos}"
    return nueva_sesion

@app.get("/sesiones/{sesion_id}/siguiente-ejercicio", response_model=EjercicioPendienteResponse)
async def obtener_siguiente_ejercicio(sesion_id: int, db: Session = Depends(get_db)):
    """Obtiene un ejercicio no respondido en esta sesión (con opciones mezcladas)"""
    
    # Verificar sesión existe y está activa
    sesion = db.get(SesionJuego, sesion_id)
    if not sesion:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    if sesion.EstadoSesion == "FINALIZADA":
        raise HTTPException(status_code=400, detail="La sesión ya finalizó")
    
    # Obtener IDs de ejercicios ya respondidos
    respondidos_query = select(RespuestaEstudiante.idEjercicio).where(
        RespuestaEstudiante.idSesion == sesion_id
    )
    ids_respondidos = db.execute(respondidos_query).scalars().all()
    
    # Buscar ejercicio no respondido
    query = select(Ejercicio).where(
        Ejercicio.Activo == True,
        Ejercicio.idEjercicio.not_in(ids_respondidos) if ids_respondidos else True
    )
    
    ejercicio = db.execute(query).first()
    
    if not ejercicio:
        # No hay más ejercicios, finalizar sesión
        sesion.EstadoSesion = "FINALIZADA"
        sesion.FechaFin = func.now()
        db.commit()
        raise HTTPException(status_code=404, detail="No hay más ejercicios pendientes")
    
    ejercicio = ejercicio[0]  # Desempaquetar
    nivel = db.get(Nivel, ejercicio.idNivel)
    
    # Mezclar opciones
    opciones = [
        ejercicio.RespuestaCorrecta,
        ejercicio.RespuestaIncorrecta1,
        ejercicio.RespuestaIncorrecta2
    ]
    random.shuffle(opciones)
    
    return {
        "idEjercicio": ejercicio.idEjercicio,
        "Pregunta": ejercicio.Pregunta,
        "Explicacion": ejercicio.Explicacion,
        "Imagen": ejercicio.Imagen,
        "TipoEjercicio": ejercicio.TipoEjercicio,
        "Dificultad": ejercicio.Dificultad,
        "Puntaje": ejercicio.Puntaje,
        "NombreNivel": nivel.NombreNivel if nivel else "",
        "Opciones": opciones
    }

@app.post("/sesiones/{sesion_id}/responder", response_model=RespuestaResponse)
async def responder_ejercicio(
    sesion_id: int,
    respuesta_in: RespuestaCreate,
    db: Session = Depends(get_db)
):
    """Guarda la respuesta del estudiante y actualiza el puntaje"""
    
    # 1. Validar sesión
    sesion = db.get(SesionJuego, sesion_id)
    if not sesion:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    if sesion.EstadoSesion == "FINALIZADA":
        raise HTTPException(status_code=400, detail="La sesión ya finalizó")
    
    # 2. Validar ejercicio
    ejercicio = db.get(Ejercicio, respuesta_in.idEjercicio)
    if not ejercicio:
        raise HTTPException(status_code=404, detail="Ejercicio no encontrado")
    
    # 3. Verificar que no se haya respondido antes
    existente = db.query(RespuestaEstudiante).where(
        RespuestaEstudiante.idSesion == sesion_id,
        RespuestaEstudiante.idEjercicio == respuesta_in.idEjercicio
    ).first()
    
    if existente:
        raise HTTPException(status_code=400, detail="Este ejercicio ya fue respondido")
    
    # 4. Evaluar respuesta
    es_correcta = respuesta_in.RespuestaDada.strip().lower() == ejercicio.RespuestaCorrecta.strip().lower()
    puntos = ejercicio.Puntaje if es_correcta else 0
    
    # 5. Guardar respuesta
    nueva_respuesta = RespuestaEstudiante(
        idSesion=sesion_id,
        idEstudiante=sesion.idEstudiante,
        idEjercicio=respuesta_in.idEjercicio,
        RespuestaDada=respuesta_in.RespuestaDada,
        EsCorrecta=es_correcta
    )
    db.add(nueva_respuesta)
    
    # 6. Actualizar puntaje de sesión
    if es_correcta:
        sesion.PuntajeTotal += puntos
    
    db.commit()
    db.refresh(nueva_respuesta)
    
    return {
        "idRespuesta": nueva_respuesta.idRespuesta,
        "EsCorrecta": es_correcta,
        "Mensaje": "¡Correcto!" if es_correcta else f"Incorrecto. La respuesta era: {ejercicio.RespuestaCorrecta}",
        "PuntosObtenidos": puntos
    }

@app.get("/sesiones/{sesion_id}/resumen", response_model=dict)
async def resumen_sesion(sesion_id: int, db: Session = Depends(get_db)):
    """Obtiene el resumen completo de una sesión"""
    
    sesion = db.get(SesionJuego, sesion_id)
    if not sesion:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    
    # Respuestas de la sesión
    respuestas = db.query(RespuestaEstudiante).where(
        RespuestaEstudiante.idSesion == sesion_id
    ).all()
    
    total = len(respuestas)
    correctas = sum(1 for r in respuestas if r.EsCorrecta)
    
    estudiante = db.get(Estudiante, sesion.idEstudiante)
    
    return {
        "idSesion": sesion.idSesion,
        "Estudiante": f"{estudiante.Nombres} {estudiante.Apellidos}" if estudiante else "",
        "Estado": sesion.EstadoSesion,
        "PuntajeTotal": sesion.PuntajeTotal,
        "EjerciciosRespondidos": total,
        "EjerciciosCorrectos": correctas,
        "PorcentajeAcierto": round((correctas / total * 100) if total > 0 else 0, 2),
        "FechaInicio": sesion.FechaInicio,
        "FechaFin": sesion.FechaFin
    }

# ============================================
# ENDPOINTS DE ESTADÍSTICAS
# ============================================

@app.get("/dashboard/", response_model=dict)
async def dashboard(db: Session = Depends(get_db)):
    """Estadísticas generales para el dashboard"""
    
    total_estudiantes = db.query(Estudiante).count()
    total_ejercicios = db.query(Ejercicio).where(Ejercicio.Activo == True).count()
    total_sesiones = db.query(SesionJuego).count()
    
    # Promedio general (solo sesiones finalizadas)
    avg_puntaje = db.query(func.avg(SesionJuego.PuntajeTotal)).where(
        SesionJuego.EstadoSesion == "FINALIZADA"
    ).scalar() or 0
    
    return {
        "totalEstudiantes": total_estudiantes,
        "totalEjercicios": total_ejercicios,
        "totalSesiones": total_sesiones,
        "promedioGeneral": round(avg_puntaje, 2)
    }
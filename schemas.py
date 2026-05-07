from pydantic import BaseModel, Field, field_validator
from datetime import datetime, date
from typing import Optional, List

# -------- GRADO --------
class GradoBase(BaseModel):
    NombreGrado: str
    Orden: int

class GradoResponse(GradoBase):
    idGrado: int
    
    class Config:
        from_attributes = True  # SQLAlchemy → Pydantic

# -------- NIVEL --------
class NivelBase(BaseModel):
    NombreNivel: str
    Descripcion: Optional[str] = None
    OrdenNivel: int
    Activo: bool = True

class NivelResponse(NivelBase):
    idNivel: int
    
    class Config:
        from_attributes = True

# -------- ESTUDIANTE --------
class EstudianteCreate(BaseModel):
    Nombres: str = Field(..., min_length=1, max_length=100)
    Apellidos: str = Field(..., min_length=1, max_length=100)
    FechaNacimiento: Optional[date] = None
    Genero: Optional[str] = Field(None, pattern="^(Masculino|Femenino)$")
    idGrado: Optional[int] = None
    Observaciones: Optional[str] = None

class EstudianteResponse(EstudianteCreate):
    idEstudiante: int
    Activo: bool
    FechaRegistro: datetime
    NombreGrado: Optional[str] = None  # Para JOIN
    
    class Config:
        from_attributes = True

# -------- EJERCICIO --------
class EjercicioCreate(BaseModel):
    idNivel: int
    TipoEjercicio: str = Field(..., pattern="^(COMPLETAR|SELECCION|ORDENAR)$")
    Pregunta: str = Field(..., min_length=1)
    RespuestaCorrecta: str = Field(..., min_length=1)
    RespuestaIncorrecta1: str = Field(..., min_length=1)
    RespuestaIncorrecta2: str = Field(..., min_length=1)
    Explicacion: Optional[str] = None
    Imagen: Optional[str] = None
    Dificultad: Optional[str] = Field(None, pattern="^(FACIL|MEDIA|DIFICIL)$")
    Puntaje: int = 10
    Activo: bool = True
    
    @field_validator('RespuestaIncorrecta1', 'RespuestaIncorrecta2')
    def respuestas_diferentes(cls, v, values):
        if 'RespuestaCorrecta' in values.data and v == values.data['RespuestaCorrecta']:
            raise ValueError('Las respuestas incorrectas deben ser diferentes a la correcta')
        return v

class EjercicioResponse(EjercicioCreate):
    idEjercicio: int
    FechaRegistro: datetime
    NombreNivel: Optional[str] = None
    
    class Config:
        from_attributes = True

# -------- SESIÓN JUEGO --------
class SesionCreate(BaseModel):
    idEstudiante: int

class SesionResponse(BaseModel):
    idSesion: int
    idEstudiante: int
    FechaInicio: datetime
    FechaFin: Optional[datetime] = None
    PuntajeTotal: int
    EstadoSesion: str
    NombreEstudiante: Optional[str] = None
    
    class Config:
        from_attributes = True

# -------- RESPUESTA --------
class RespuestaCreate(BaseModel):
    idEjercicio: int
    RespuestaDada: str

class RespuestaResponse(BaseModel):
    idRespuesta: int
    EsCorrecta: bool
    Mensaje: str
    PuntosObtenidos: int
    
    class Config:
        from_attributes = True

# -------- EJERCICIO PENDIENTE (para el juego) --------
class EjercicioPendienteResponse(BaseModel):
    idEjercicio: int
    Pregunta: str
    Explicacion: Optional[str]
    Imagen: Optional[str]
    TipoEjercicio: str
    Dificultad: Optional[str]
    Puntaje: int
    NombreNivel: str
    Opciones: List[str]  # Las 3 opciones mezcladas
    
    class Config:
        from_attributes = True
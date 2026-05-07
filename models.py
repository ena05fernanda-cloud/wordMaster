
from sqlalchemy import String, Integer, ForeignKey, CheckConstraint, DateTime, Date, Boolean, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from typing import Optional, List
from  database  import Base
# ------------------------------------------------------------
# TABLA: grado
# ------------------------------------------------------------
class Grado(Base):
    __tablename__ = "grado"
    idGrado: Mapped[int] = mapped_column(primary_key=True)
    NombreGrado: Mapped[str] = mapped_column(String(50))
    Orden: Mapped[int] = mapped_column(Integer)

    # Relación con estudiantes
    estudiantes: Mapped[List["Estudiante"]] = relationship(back_populates="grado")


# ------------------------------------------------------------
# TABLA: nivel
# ------------------------------------------------------------
class Nivel(Base):
    __tablename__ = "nivel"
    idNivel: Mapped[int] = mapped_column(primary_key=True)
    NombreNivel: Mapped[str] = mapped_column(String(100))
    Descripcion: Mapped[Optional[str]] = mapped_column(String(255))
    OrdenNivel: Mapped[int] = mapped_column(Integer)
    Activo: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relaciones
    ejercicios: Mapped[List["Ejercicio"]] = relationship(back_populates="nivel")
    progresos: Mapped[List["ProgresoNivel"]] = relationship(back_populates="nivel")


# ------------------------------------------------------------
# TABLA: estudiante
# ------------------------------------------------------------
class Estudiante(Base):
    __tablename__ = "estudiante"
    idEstudiante: Mapped[int] = mapped_column(primary_key=True)
    Nombres: Mapped[str] = mapped_column(String(100))
    Apellidos: Mapped[str] = mapped_column(String(100))
    FechaNacimiento: Mapped[Optional[datetime]] = mapped_column(Date)
    Genero: Mapped[Optional[str]] = mapped_column(String(20))
    Observaciones: Mapped[Optional[str]] = mapped_column(String(255))  # TEXT en BD, pero String(255) es suficiente
    Activo: Mapped[bool] = mapped_column(Boolean, default=True)
    FechaRegistro: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    idGrado: Mapped[Optional[int]] = mapped_column(ForeignKey("grado.idGrado"))

    # Relaciones
    grado: Mapped[Optional["Grado"]] = relationship(back_populates="estudiantes")
    sesiones: Mapped[List["SesionJuego"]] = relationship(back_populates="estudiante")
    respuestas: Mapped[List["RespuestaEstudiante"]] = relationship(back_populates="estudiante")
    progresos: Mapped[List["ProgresoNivel"]] = relationship(back_populates="estudiante")


# ------------------------------------------------------------
# TABLA: ejercicio (con respuestas embebidas)
# ------------------------------------------------------------
class Ejercicio(Base):
    __tablename__ = "ejercicio"
    idEjercicio: Mapped[int] = mapped_column(primary_key=True)
    idNivel: Mapped[int] = mapped_column(ForeignKey("nivel.idNivel"))
    TipoEjercicio: Mapped[str] = mapped_column(String(50))
    Pregunta: Mapped[str] = mapped_column(String(255))
    RespuestaCorrecta: Mapped[str] = mapped_column(String(255))
    RespuestaIncorrecta1: Mapped[str] = mapped_column(String(255))
    RespuestaIncorrecta2: Mapped[str] = mapped_column(String(255))
    Explicacion: Mapped[Optional[str]] = mapped_column(String(255))
    Imagen: Mapped[Optional[str]] = mapped_column(String(255))
    Dificultad: Mapped[Optional[str]] = mapped_column(String(20))
    Puntaje: Mapped[int] = mapped_column(Integer, default=10)
    Activo: Mapped[bool] = mapped_column(Boolean, default=True)
    FechaRegistro: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # Relaciones
    nivel: Mapped["Nivel"] = relationship(back_populates="ejercicios")
    respuestas: Mapped[List["RespuestaEstudiante"]] = relationship(back_populates="ejercicio")
    # Si usas opcion_ejercicio:
    opciones: Mapped[List["OpcionEjercicio"]] = relationship(back_populates="ejercicio", cascade="all, delete-orphan")


# ------------------------------------------------------------
# TABLA: sesion_juego
# ------------------------------------------------------------
class SesionJuego(Base):
    __tablename__ = "sesion_juego"
    idSesion: Mapped[int] = mapped_column(primary_key=True)
    idEstudiante: Mapped[int] = mapped_column(ForeignKey("estudiante.idEstudiante"))
    FechaInicio: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    FechaFin: Mapped[Optional[datetime]] = mapped_column(DateTime)
    PuntajeTotal: Mapped[int] = mapped_column(Integer, default=0)
    EstadoSesion: Mapped[str] = mapped_column(String(20), default="EN_CURSO")

    # Relaciones
    estudiante: Mapped["Estudiante"] = relationship(back_populates="sesiones")
    respuestas: Mapped[List["RespuestaEstudiante"]] = relationship(back_populates="sesion")


# ------------------------------------------------------------
# TABLA: respuesta_estudiante
# ------------------------------------------------------------
class RespuestaEstudiante(Base):
    __tablename__ = "respuesta_estudiante"
    idRespuesta: Mapped[int] = mapped_column(primary_key=True)
    idSesion: Mapped[int] = mapped_column(ForeignKey("sesion_juego.idSesion"))
    idEstudiante: Mapped[int] = mapped_column(ForeignKey("estudiante.idEstudiante"))
    idEjercicio: Mapped[int] = mapped_column(ForeignKey("ejercicio.idEjercicio"))
    RespuestaDada: Mapped[str] = mapped_column(String(255))
    EsCorrecta: Mapped[bool] = mapped_column(Boolean)
    TiempoSegundos: Mapped[Optional[int]] = mapped_column(Integer)
    FechaRespuesta: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # Relaciones
    sesion: Mapped["SesionJuego"] = relationship(back_populates="respuestas")
    estudiante: Mapped["Estudiante"] = relationship(back_populates="respuestas")
    ejercicio: Mapped["Ejercicio"] = relationship(back_populates="respuestas")


# ------------------------------------------------------------
# TABLA: progreso_nivel
# ------------------------------------------------------------
class ProgresoNivel(Base):
    __tablename__ = "progreso_nivel"
    idProgreso: Mapped[int] = mapped_column(primary_key=True)
    idEstudiante: Mapped[int] = mapped_column(ForeignKey("estudiante.idEstudiante"))
    idNivel: Mapped[int] = mapped_column(ForeignKey("nivel.idNivel"))
    EjerciciosCompletados: Mapped[int] = mapped_column(Integer, default=0)
    EjerciciosCorrectos: Mapped[int] = mapped_column(Integer, default=0)
    EjerciciosIncorrectos: Mapped[int] = mapped_column(Integer, default=0)
    PuntajeAcumulado: Mapped[int] = mapped_column(Integer, default=0)
    PorcentajeAvance: Mapped[Optional[float]] = mapped_column(Numeric(5,2), default=0.00)
    UltimaFecha: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Relaciones
    estudiante: Mapped["Estudiante"] = relationship(back_populates="progresos")
    nivel: Mapped["Nivel"] = relationship(back_populates="progresos")


# ------------------------------------------------------------
# TABLA: opcion_ejercicio (opcional, si la usas)
# ------------------------------------------------------------
class OpcionEjercicio(Base):
    __tablename__ = "opcion_ejercicio"
    idOpcion: Mapped[int] = mapped_column(primary_key=True)
    idEjercicio: Mapped[int] = mapped_column(ForeignKey("ejercicio.idEjercicio", ondelete="CASCADE"))
    TextoOpcion: Mapped[str] = mapped_column(String(255))
    EsCorrecta: Mapped[bool] = mapped_column(Boolean, default=False)
    OrdenOpcion: Mapped[int] = mapped_column(Integer, default=1)

    # Relación
    ejercicio: Mapped["Ejercicio"] = relationship(back_populates="opciones")
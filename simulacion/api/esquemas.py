import math
from typing import Any

from pydantic import BaseModel, Field, model_validator


class EstadoServicio(BaseModel):
    estado: str
    version: str
    
class ParametrosSimulacion(BaseModel):
    iteraciones: int = Field(gt=0)
    semilla: int
    primeraFila: int = Field(ge=0)
    cantidadFilas: int = Field(gt=0)

    @model_validator(mode="after")
    def validarPrimeraFila(self) -> "ParametrosSimulacion":
        if self.primeraFila >= self.iteraciones:
            raise ValueError("La primera fila debe ser menor que las iteraciones")
        return self
    
class ParametrosPiezas(BaseModel):
    mediaExponencial: float = Field(gt=0)
    probPiezaUno: float = Field(ge=0, le=1)
    probPiezaDos: float = Field(ge=0, le=1)
    probPiezaTres: float = Field(ge=0, le=1)

    @model_validator(mode="after")
    def validarProbabilidades(self) -> "ParametrosPiezas":
        total = self.probPiezaUno + self.probPiezaDos + self.probPiezaTres
        if not math.isclose(total, 1.0, abs_tol=1e-9):
            raise ValueError("Las probabilidades de las piezas deben sumar 1")
        return self

class ParametrosMaquinas(BaseModel):
    mediaPiezaUno: float = Field(gt=0)
    desviacionPiezaUno: float = Field(ge=0)
    mediaPiezaDos: float = Field(gt=0)
    desviacionPiezaDos: float = Field(ge=0)
    mediaPiezaTres: float = Field(gt=0)
    desviacionPiezaTres: float = Field(ge=0)

class ParametrosEuler(BaseModel):
    paso: float = Field(default=1, gt=0)
    
class ParametrosTornos(BaseModel):
    tiempoReprogramacion: float = Field(default=2, ge=0)
    tiempoDescarga: float = Field(default=45, gt=0)
    capacidadAlimentador: int = Field(default=3, gt=0)
    capacidadDesperdicio: float = Field(default=20, gt=0)


class SolicitudSimulacion(BaseModel):
    simulacion: ParametrosSimulacion
    piezas: ParametrosPiezas
    maquinas: ParametrosMaquinas
    euler: ParametrosEuler = Field(default_factory=ParametrosEuler)
    tornos: ParametrosTornos = Field(default_factory=ParametrosTornos)


class RespuestaSimulacion(BaseModel):
    vectorEstado: list[dict[str, Any]]
    piezasProcesadas: int
    

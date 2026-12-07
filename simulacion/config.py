from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracion(BaseSettings):
    """Configuracion de infraestructura cargada desde variables de entorno."""

    nombre: str = "Simulacion CNC API"
    entorno: str = "desarrollo"
    version: str = "0.1.0"
    origenes_cors: list[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://localhost:5173"]
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="APP_",
        extra="ignore",
    )

    @field_validator("origenes_cors", mode="before")
    @classmethod
    def separar_origenes(cls, valor: object) -> object:
        if isinstance(valor, str) and not valor.strip().startswith("["):
            return [origen.strip() for origen in valor.split(",") if origen.strip()]
        return valor


@lru_cache
def obtener_configuracion() -> Configuracion:
    return Configuracion()


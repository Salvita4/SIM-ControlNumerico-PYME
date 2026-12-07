"""Estados y enumeraciones de la simulacion."""
from enum import StrEnum


class EstadoTorno(StrEnum):
    LIBRE = "libre"
    MECANIZANDO = "mecanizando"
    REPROGRAMANDO = "reprogramando"
    DESCARGANDO = "descargando"


class EstadoPieza(StrEnum):
    ESPERANDO = "esperando"
    EN_ALIMENTADOR = "en_alimentador"
    EN_REPROGRAMACION = "en_reprogramacion"
    EN_MECANIZADO = "en_mecanizado"
    PAUSADA = "pausada"
    FINALIZADA = "finalizada"
    

class TipoEvento(StrEnum):
    INICIO = "inicio"
    LLEGADA_PIEZA = "llegada_pieza"
    FIN_REPROGRAMACION = "fin_reprogramacion"
    FIN_MECANIZADO = "fin_mecanizado"
    FIN_DESCARGA = "fin_descarga"
    LLENADO_RECIPIENTE = "llenado_recipiente"
    FIN_SIMULACION = "fin_simulacion"

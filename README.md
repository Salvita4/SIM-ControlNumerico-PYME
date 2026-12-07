# Simulacion CNC - backend

Backend FastAPI para una simulacion de eventos discretos con dos tornos de control
numerico.

## Puesta en marcha

Requiere Python 3.11 o superior.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn simulacion.main:app --reload
```

La documentacion interactiva queda disponible en <http://127.0.0.1:8000/docs>.

Endpoints disponibles:

- `GET /api/v1/salud`: comprueba el servicio.
- `POST /api/v1/simulaciones`: ejecuta el motor y devuelve el vector de estado.

## Frontend Vue + Ionic

El frontend se encuentra en `frontend/` y consume la URL configurada en
`VITE_API_URL` (por defecto `http://127.0.0.1:8000/api/v1`). Para ejecutarlo:

```bash
cd frontend
npm install
npm run dev
```

Con backend y frontend levantados, abrir <http://127.0.0.1:5173>. La interfaz
convierte los porcentajes ingresados por el usuario a probabilidades decimales y
envia los bloques `simulacion`, `piezas`, `maquinas`, `euler` y `tornos` que valida
FastAPI.

## Estructura

```text
simulacion/
├── main.py                  # crea y configura FastAPI
├── config.py                # variables de entorno
├── api/                     # contrato HTTP con el frontend
│   ├── esquemas.py
│   └── rutas.py
├── dominio/                 # conceptos del problema, sin depender de FastAPI
│   ├── pieza.py
│   ├── torno.py
│   ├── estados.py
│   └── eventos.py
├── motor/                   # algoritmo y herramientas matematicas
│   ├── simulador.py
│   ├── distribuciones.py
│   └── euler.py
└── resultados/              # vector de estado y estadisticas
    ├── estadisticas.py
    └── vector_estado.py
```

La estructura separa cuatro responsabilidades:

1. **API:** recibe los parametros y devuelve datos al frontend.
2. **Dominio:** representa piezas, torno, estados y eventos.
3. **Motor:** avanza el reloj, selecciona y procesa eventos.
4. **Resultados:** define fotografias independientes del vector de estado.

## Flujo de una iteracion

`Simulador.generarFilaActual()` mantiene el orden fundamental del modelo:

1. Acumula ocio y desperdicio durante el intervalo que acaba de finalizar.
2. Avanza el reloj al instante del evento.
3. Llama a la funcion particular del evento.
4. Guarda una fotografia independiente del estado resultante.

La simulacion avanza sobre objetos `Pieza`, `Torno` y colas FIFO. El vector es una
salida del motor y no se utiliza para calcular la fila siguiente.

## Correspondencia con el vector propuesto

`FilaVectorEstado` agrupa las columnas del Excel para evitar una lista extensa de
posiciones numericas:

| Grupo del Excel | Atributo |
|---|---|
| i, evento, reloj | `iteracion`, `evento`, `reloj` |
| Llegada de piezas | `llegada: CeldasLlegada` |
| Colas | `colaGeneral`, `alimentadorTorno1`, `alimentadorTorno2` |
| TCN 1 | `torno1: EstadoTornoVector` |
| TCN 2 | `torno2: EstadoTornoVector` |
| Acumuladores | `tiempoOciosoTorno1`, `tiempoOciosoTorno2` |
| Piezas | `piezas: tuple[EstadoPiezaVector, ...]` |
| Resultado | `tiempoMaximoEspera` |

Los RND y tiempos de mecanizado sólo se cargan en la fila donde se generan. Los
instantes programados y estados se fotografian en todas las filas. Las piezas son
dinamicas, por lo que no se limita el vector a las cinco piezas dibujadas en la
planilla.

Box-Muller produce dos normales estandar por cada par de RND. El motor usa la
primera y conserva la segunda en `normalBoxMullerPendiente`. Cuando se consume esa
reserva se genera el tiempo de mecanizado sin cargar nuevos RND; la fila lo indica
con `usoNormalReservada`.

Euler integra el desperdicio con `D' = tasa` hasta la capacidad `C = 20`. El
parametro `paso` se expresa en unidades Euler, donde una unidad representa dos
minutos. Por eso la proxima descarga se programa como
`reloj + tiempo_euler * 120` segundos. El paso `h` se mantiene fijo y la descarga
se programa en el primer paso que alcanza o supera la capacidad.

El motor procesa todas las iteraciones, pero sólo conserva el rango indicado por
`primeraFila` y `cantidadFilas`, más la última fila si quedó fuera de ese rango.

Para sostener corridas grandes, las filas fuera del rango no se fotografían y las
piezas finalizadas se reemplazan por un contador. El cálculo especializado de Euler
es O(1), ya que la derivada de desperdicio es constante. Como referencia local, una
corrida de 1.000.000 de eventos con 100 filas solicitadas demoró aproximadamente
10,8 segundos y utilizó 32 MB de memoria.

## Pruebas

```bash
pytest
ruff check .
```


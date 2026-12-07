# Simulación CNC: dominio, reglas y supuestos

Este documento resume el modelo implementado para dos tornos de control numérico
(TCN), el significado de las columnas del vector de estado y las decisiones de
modelado utilizadas.

## 1. Idea general

Es una simulación de eventos discretos: el reloj no avanza segundo a segundo,
sino directamente hasta el próximo evento programado.

En cada iteración se sigue este orden:

1. Se busca el menor tiempo entre todos los eventos programados.
2. Se acumulan el ocio y el desperdicio correspondientes al intervalo terminado.
3. Se avanza el reloj hasta el evento.
4. Se procesa el evento y se actualiza el sistema.
5. Se guarda una fotografía en el vector de estado, si la fila pertenece al rango
   solicitado.

El vector es solamente una salida para visualizar la simulación. El motor conserva
su propio estado y no usa las filas anteriores para calcular la siguiente.

## 2. Elementos del dominio

### Piezas

Cada pieza posee:

- un identificador único;
- un tipo: 1, 2 o 3;
- un estado;
- el reloj en el que comenzó su espera;
- el reloj en el que comenzó por primera vez su mecanizado.

Estados posibles de una pieza:

```text
esperando → en_alimentador → en_reprogramacion → en_mecanizado → finalizada
                                                      ↕
                                                   pausada
```

La pausa ocurre cuando debe vaciarse el recipiente de desperdicios. Al terminar la
descarga, la misma pieza continúa su mecanizado.

### Tornos

Cada torno tiene:

- un alimentador FIFO con capacidad limitada;
- una pieza actual, si corresponde;
- el último tipo para el que quedó programado;
- desperdicio acumulado;
- tiempos de eventos futuros;
- tiempo ocioso acumulado.

Estados posibles del torno:

- `libre`: no tiene una pieza para procesar;
- `reprogramando`: se está preparando para una pieza;
- `mecanizando`: está procesando una pieza;
- `descargando`: está vaciando el recipiente de desperdicios.

## 3. Llegadas y tipos de pieza

El tiempo entre llegadas sigue una distribución exponencial:

```text
tiempo entre llegadas = -media × ln(1 - RND)
próxima llegada = reloj actual + tiempo entre llegadas
```

El tipo se obtiene con otro número uniforme y probabilidades acumuladas:

```text
RND < P(tipo 1)                         → tipo 1
RND < P(tipo 1) + P(tipo 2)             → tipo 2
en otro caso                             → tipo 3
```

Las tres probabilidades deben sumar 1.

## 4. Política de colas y asignación

Existe una cola general FIFO y un alimentador FIFO por torno.

La distribución siempre analiza la primera pieza de la cola general. Para esa
pieza se aplica esta política:

1. Se consideran únicamente los tornos cuyo alimentador tenga capacidad.
2. Si ninguno tiene capacidad, la distribución se detiene y la pieza permanece en
   la cola general.
3. Si sólo uno tiene capacidad, se elige ese torno.
4. Si ambos tienen capacidad y exactamente uno termina su alimentador con una
   pieza del mismo tipo, se elige ese torno.
5. En cualquier otro caso, se elige el alimentador con menos piezas.
6. Si ambos tienen la misma cantidad, el desempate favorece al TCN 1.

Después de asignar una pieza, se continúa distribuyendo desde el frente de la cola
general hasta que la cola quede vacía o ambos alimentadores estén llenos.

### Supuestos importantes de asignación

- La coincidencia de tipo se compara contra **la última pieza del alimentador**, no
  contra la pieza que el torno está mecanizando ni contra su `ultimoTipo`.
- Cada alimentador respeta FIFO: el torno toma siempre su primera pieza.
- Un torno que estaba libre y recibe una pieza la retira inmediatamente de su
  alimentador y **siempre se reprograma**, aunque anteriormente haya trabajado ese
  mismo tipo.
- Un torno que termina una pieza y toma otra sin haber quedado libre sólo se
  reprograma si el nuevo tipo es distinto de `ultimoTipo`.

## 5. Reprogramación y mecanizado

Cuando corresponde reprogramar:

```text
fin de reprogramación = reloj actual + tiempo de reprogramación
```

Cuando termina la reprogramación, comienza el mecanizado.

El tiempo de mecanizado depende del tipo de pieza y sigue una normal con la media y
desviación configuradas para ese tipo. Se usa Box-Muller, que produce dos normales
por cada par de RND:

- la primera se usa inmediatamente;
- la segunda queda reservada para el siguiente tiempo de mecanizado;
- si la normal genera un tiempo menor o igual que cero, se vuelve a generar hasta
  obtener un tiempo positivo.

Al comenzar el mecanizado:

```text
fin de mecanizado = reloj actual + tiempo de mecanizado
```

## 6. Tiempo de espera y espera máxima

La espera comienza cuando la pieza llega al sistema, antes de entrar a la cola
general. Termina la primera vez que comienza su mecanizado.

```text
espera de la pieza = reloj al iniciar mecanizado - reloj de llegada
espera máxima = máximo(espera máxima anterior, espera de la pieza)
```

Por lo tanto, la espera incluye:

- permanencia en la cola general;
- permanencia en el alimentador;
- tiempo de reprogramación previo al primer mecanizado.

La espera se evalúa cada vez que una pieza comienza a mecanizarse. Una reanudación
posterior a una descarga no vuelve a computarla, porque esa pieza ya había iniciado
su mecanizado.

## 7. Desperdicio y próxima descarga

El desperdicio sólo aumenta mientras el torno está en estado `mecanizando`.

La tasa depende del torno y del tipo de la pieza actual:

```text
TCN 1: tasa = 0,4 × tipo
TCN 2: tasa = 5 / tipo
```

Una unidad del cálculo de desperdicio equivale a 120 segundos del reloj:

```text
incremento = (tiempo transcurrido / 120) × tasa
```

La columna `Próx. descarga` contiene un **instante absoluto del reloj**, no una
duración. Conceptualmente sería más preciso llamarla `Próximo llenado del
recipiente`:

```text
tiempo exacto en unidades = (capacidad - desperdicio actual) / tasa
pasos Euler = techo(tiempo exacto en unidades / h)
tiempo hasta llenarse = pasos Euler × h × 120
próxima descarga = reloj actual + tiempo hasta llenarse
```

Ejemplo:

```text
reloj actual = 500 s
capacidad = 20
desperdicio actual = 8
tasa = 4 cada 120 s

tiempo exacto = (20 - 8) / 4 = 3 unidades
pasos con h = 1: techo(3 / 1) = 3
tiempo hasta llenarse = 3 × 1 × 120 = 360 s
próxima descarga = 500 + 360 = 860 s
```

Cuando la división no es exacta, se usa el siguiente paso completo y `D(i+1)`
puede superar 20. Cuando el reloj llega al instante programado, comienza la
descarga.

### Comportamiento de la descarga

- Si la pieza termina antes del llenado, se desprograma ese llenado, pero se
  conserva el desperdicio acumulado.
- Al comenzar la próxima pieza se calcula un nuevo llenado desde el desperdicio
  existente y con la tasa de la nueva pieza.
- Si el recipiente se llena primero, se pausa la pieza, el desperdicio vuelve a
  cero y se programa `finDescarga`.
- Al terminar la descarga, la pieza continúa con el tiempo de mecanizado que le
  faltaba y se programa un nuevo llenado.
- Si el llenado y el fin de mecanizado coinciden, primero se finaliza la pieza y se
  realiza la descarga sin una pieza activa.

El parámetro de Euler `h` está expresado en unidades de 120 segundos. Como la tasa
es constante, la implementación obtiene en O(1) la cantidad de pasos completos
necesarios. El paso se mantiene fijo, incluso en la última fila, por lo que el
resultado final puede superar la capacidad.

## 8. Eventos programables

Los eventos que compiten por ser el próximo son:

1. llegada de pieza;
2. fin de reprogramación del TCN 1;
3. fin de mecanizado del TCN 1;
4. llenado del recipiente del TCN 1;
5. fin de descarga del TCN 1;
6. fin de reprogramación del TCN 2;
7. fin de mecanizado del TCN 2;
8. llenado del recipiente del TCN 2;
9. fin de descarga del TCN 2.

Se procesa el candidato con menor tiempo.

### Desempates simultáneos

El orden anterior también establece el desempate:

- una llegada tiene prioridad frente a eventos de tornos con el mismo reloj;
- los eventos del TCN 1 tienen prioridad frente a los equivalentes del TCN 2;
- dentro de un torno se respeta el orden listado;
- el caso especial de fin de mecanizado y llenado simultáneos se detecta
  explícitamente para finalizar la pieza e iniciar la descarga correctamente.

Los demás eventos empatados no desaparecen: se procesan en iteraciones posteriores
con el mismo valor de reloj, por lo que no transcurre tiempo entre ellos.

## 9. Significado de `math.inf`

Internamente, `math.inf` significa que un evento no está programado.

Ejemplo: un torno libre no tiene fin de mecanizado.

```python
torno.finMecanizado = math.inf
```

Esto permite colocar todos los tiempos en la misma lista y elegir el mínimo. Los
eventos desprogramados nunca ganan frente a un tiempo finito.

```text
próxima llegada       = 120
fin reprogramación    = 150
fin mecanizado        = infinito
próxima descarga      = infinito

próximo evento        = 120
```

Para mostrar el vector, los infinitos se convierten a `None`, que el frontend
representa con `—`.

En resumen:

- número finito: evento programado para ese instante;
- `math.inf`: evento desprogramado internamente;
- `None` o `—`: representación visual del evento desprogramado.

## 10. Cómo leer el vector de estado

Cada fila representa el estado **después de procesar** el evento indicado.

### Datos generados sólo en una fila

Los siguientes valores aparecen únicamente cuando se generan:

- RND y tiempo entre llegadas;
- RND usado para elegir el tipo;
- RND de Box-Muller;
- tiempo de mecanizado generado;
- indicador de uso de una normal reservada.

Que aparezca `—` en otra fila no significa que el sistema haya olvidado el evento;
simplemente no se generó un nuevo valor allí.

### Datos persistentes

Los estados y los instantes todavía programados se muestran en todas las filas:

- próxima llegada;
- fin de reprogramación;
- fin de mecanizado;
- próximo llenado/descarga;
- fin de descarga;
- colas, alimentadores, desperdicio y acumuladores.

Cuando el evento se cumple o deja de ser válido, su instante pasa a `—`.

### Diferencia entre tiempo e instante

- `T. llegada`, `T. mecanizado`, `T. restante` y los tiempos configurados son
  duraciones.
- `Próx. llegada`, `Fin reprog.`, `Fin mecan.`, `Próx. descarga` y `Fin descarga`
  son instantes absolutos del reloj.

## 11. Acumuladores y memoria

- El tiempo ocioso de un torno aumenta únicamente mientras está `libre`.
- El desperdicio aumenta únicamente mientras está `mecanizando`.
- Las piezas finalizadas se eliminan del conjunto activo y se resumen en el
  contador `piezasProcesadas`.
- El motor ejecuta todas las iteraciones solicitadas, pero conserva sólo el rango
  definido por `primeraFila` y `cantidadFilas`, más la última fila si quedó fuera
  del rango.

## 12. Resumen rápido para un machete

```text
Próximo evento = mínimo de los 9 tiempos programables
math.inf        = evento no programado
— en la tabla   = math.inf convertido a None

Próxima llegada = reloj + exponencial(media)
Fin reprog.     = reloj + tiempo de reprogramación
Fin mecan.      = reloj + normal positiva(media y desviación del tipo)

Espera pieza    = inicio de mecanizado - llegada al sistema
Espera máxima   = máximo de todas las esperas al iniciar mecanizado

Desperdicio     += (delta de reloj / 120) × tasa
Pasos Euler     = techo(((capacidad - desperdicio) / tasa) / h)
Próx. descarga  = reloj + pasos Euler × h × 120

Asignación:
1. Sólo alimentadores con capacidad
2. Si uno disponible → ese
3. Si uno solo coincide con el último tipo de su alimentador → ese
4. Si no → alimentador más corto
5. Empate → TCN 1

Torno previamente libre + nueva pieza → siempre reprograma
Torno activo + siguiente pieza del mismo último tipo → mecaniza sin reprogramar
```

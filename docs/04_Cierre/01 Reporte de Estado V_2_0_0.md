# Reporte de Estado del Proyecto (Status Report)

**Proyecto:** EcoLogística Lima
**Fecha de corte:** 30/11/2026 (America/Lima)
**Versión:** 2.0.0
**Retorno:** [Volver al README principal](../../README.md)

Este reporte usa el cierre técnico y los indicadores académicos consolidados en el [Reporte EVM V_2_1_0](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_2_1_0.md) y los [Tableros V_2_1_0](04%20Tableros%20de%20Control%20-%20H%C3%ADbridos%20V_2_1_0.md). Los datos de gestión de PV, EV, AC y flujo corresponden al escenario académico de cierre declarado allí.

## 1. Información de alcance

### Logros completados

- Cierre técnico del Sprint 4 al 30/11/2026, respaldado por los commits `7601325` y `2e3c06e`.
- Cierre de los 24 ítems de seguimiento: 19 estaban hechos técnicamente al 17/11 y los 5 restantes concluyeron al corte.
- 216 pruebas backend aprobadas, 15 pruebas de navegador aprobadas, typecheck, build y Ruff aprobados; ESLint sin errores y con dos advertencias preexistentes.
- Migraciones, restricciones, RLS configurada, arranque HTTP 200 y evidencias visuales de CI, Supabase e interfaz.

### Cambios al alcance

El registro de cierre documenta operaciones administrativas de pedidos y rutas, cancelación, reoptimización, planificación con origen, cuentas de conductor, reporte de sostenibilidad y carga agrupada. Estos ajustes consolidaron el alcance técnico de cierre sin alterar el BAC de S/ 500.00 usado en EVM.

### Información de calidad

La validación final registra 216 pruebas backend y 15 pruebas de navegador aprobadas. La captura de CI muestra checks de frontend, backend y e2e aprobados. La calidad se interpreta junto con las condiciones de ejecución: SQLite e identidad desechable en pruebas destructivas y mediciones locales para rendimiento.

## 2. Información de cronograma

| Aspecto | Estado al corte |
|---|---|
| Hito planificado | H-07 — Cierre/Release: 17/11/2026 |
| Resultado real | Cierre técnico: 30/11/2026 |
| Variación | 13 días calendario |
| Trabajo al 17/11 | 19 de 24 ítems hechos; 5 en progreso |
| Trabajo al 30/11 | 24 de 24 ítems hechos técnicamente |
| SPI de cierre | 1.00 |

La causa raíz de la desviación fue la finalización posterior de los cinco ítems que permanecían en progreso al 17/11. El impacto fue un cierre técnico fuera de la fecha del hito, sin trabajo pendiente dentro del conjunto de 24 ítems al corte. La acción aplicada fue consolidar cambios, pruebas, CI y documentación de cierre; para siguientes periodos, el tablero propone seguimiento semanal de SPI y días de desviación.

## 3. Información de costos

| Indicador | Resultado |
|---|---:|
| BAC / PV / EV | S/ 500.00 |
| AC / EAC | S/ 480.00 |
| CV / VAC | S/ 20.00 favorable |
| CPI / CSI | 1.0417 |
| ETC | S/ 0.00 |
| Consumo del BAC | 96 % |

La variación favorable de S/ 20.00 proviene del escenario EVM de cierre: el trabajo final equivalente a S/ 50.00 se completó en el periodo 18–30/11 con un costo considerado de S/ 40.00. El resultado deja una reserva de S/ 20.00 sobre el BAC y no requiere costo adicional dentro del cierre técnico.

## 4. Proyección (Look Ahead)

| Entregable o actividad del siguiente periodo | Resultado esperado | Costo planificado |
|---|---|---:|
| Conservación de evidencia de cierre | Mantener commits, resultados de pruebas y tableros como línea base de cierre | S/ 0.00 (ETC) |
| Medición IMPS comparable | Evaluar reducción de distancia con meta ≥5 %, 100 % de asignaciones factibles y tiempo ≤30 s | Fuera del EAC de cierre |
| Monitoreo de disponibilidad y escenario 50/5 | Ampliar la evidencia operativa del PMV | Fuera del EAC de cierre |

## 5. Riesgos, incidentes y comentarios

| ID / tema | Estado | Respuesta aplicada o prevista |
|---|---|---|
| Desviación del hito final | Cerrado técnicamente; 13 días de diferencia | Cierre de los 5 ítems finales y consolidación de evidencia. |
| Capacidad de vehículos | Corregido | Validación de volumen, capacidad compatible y pruebas de regresión. |
| Integración remota | Ámbar | Mantener pruebas de escritura, concurrencia y sesión real como ampliación operativa. |
| GPS, tráfico y PostGIS | Fuera del cierre técnico | No presentarlos como capacidades verificadas del PMV. |
| Sostenibilidad | Simulación controlada | Aplicar IMPS con una línea base comparable antes de informar una mejora operativa. |

**Comentario de cierre:** el alcance técnico y los 24 ítems de seguimiento concluyeron; el costo de cierre se mantuvo en 96 % del BAC y la variación principal es la desviación calendario de 13 días.

**Fuentes:** [Acta](../01_Inicio/02.%20Acta%20de%20constituci%C3%B3n%20V_1_0_1.md), [Registro de cambios](Evaluacion_y_Resultados/REGISTRO_CAMBIOS_2026-11-29.md), [EVM V_2_1_0](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_2_1_0.md) y [Tableros V_2_1_0](04%20Tableros%20de%20Control%20-%20H%C3%ADbridos%20V_2_1_0.md).

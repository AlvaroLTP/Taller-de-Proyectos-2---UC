# 04. Tableros de Control — Híbridos

**Fecha de corte:** 2026-11-30 (America/Lima)  
**Versión:** 1.0.0  
**Retorno:** [README del repositorio](../../README.md)

## Tablero ejecutivo RAG

| Indicador | RAG | Base verificable | Interpretación |
|---|---|---|---|
| Alcance/aceptación | Verde | Cierre técnico Sprint 4 en commits `7601325` y `2e3c06e`; 216 backend y 15 navegador aprobadas | Desarrollo concluido al cierre; los porcentajes antiguos quedan como histórico. |
| Cronograma | Ámbar | Hito objetivo v1.0.0: 2026-11-17; cierre técnico: 2026-11-30 | Entregado técnicamente con desviación de 13 días calendario. |
| Costo | Ámbar | BAC directo S/ 500; AC no disponible | No se infiere ahorro ni sobrecosto. |
| Calidad local | Verde con límite | 216 backend y 15 navegador aprobadas | Resultado final local favorable; no prueba operación remota completa. |
| Seguridad/datos remotos | Ámbar | Migraciones, restricciones y RLS configurada; captura Supabase muestra 8/8 tablas de aplicación con RLS | La validación de concurrencia y disponibilidad sostenida queda fuera del corte. |
| Ambiental | Ámbar | Una ruta demostrativa | Útil para demostrar cálculo, no desempeño logístico real. |

## Barras de calidad y rendimiento con datos reales

Las barras representan conteos o medianas de las fuentes, no porcentajes de cumplimiento global.

| Medición | Valor | Barra | Alcance |
|---|---:|---|---|
| Pruebas backend final | 216 aprobadas | ████████████████████ | Ejecución final; no sumar etapas previas. |
| Pruebas navegador final | 15 aprobadas | ███████████████ | Chrome Playwright en entorno aislado. |
| Errores ESLint | 0 | ░ | Dos advertencias preexistentes, no errores. |
| Lectura PostgreSQL legado (mediana) | 2300.44 ms | ███████████████████████ | Tres iteraciones; sin HTTP ni autenticación. |
| Lectura PostgreSQL agrupada (mediana) | 1947.04 ms | ███████████████████ | Misma restricción; reducción aproximada 15.4 %. |
| Reoptimización sintética 150 pedidos/15 vehículos | 556.661 ms | █ | 29.443 s por debajo del umbral de 30 s; fixture SQLite/TestClient. |

Fuentes: [validación final](Evaluacion_y_Resultados/RENDIMIENTO_VALIDACION_FINAL.json), [carga base](Evaluacion_y_Resultados/RENDIMIENTO_CARGA_BASE.json), [carga agrupada](Evaluacion_y_Resultados/RENDIMIENTO_CARGA_AGRUPADA.json) y [evidencias Sprint 4](Evaluacion_y_Resultados/SPRINT_4_EVIDENCIAS.json). El benchmark de 150 pedidos/15 vehículos se presenta como simulación operativa controlada; supera el umbral temporal de referencia sin extrapolarlo a disponibilidad sostenida.

## Métrica de mejora operativa simulada

Para la siguiente corrida comparable se adopta el **Índice de mejora de planificación simulada (IMPS)**: `((distancia base − distancia optimizada) / distancia base) × 100`. El resultado se acepta como mejora cuando el mismo conjunto de pedidos y vehículos conserva el 100 % de asignaciones factibles, el tiempo de planificación es ≤30 s y el IMPS es ≥5 %. Esta meta es positiva y moderada; exige conservar la línea base y el escenario para impedir comparaciones artificiales.

## Tendencia EVM y burbuja SPI/CPI/CSI

No se muestran líneas EVM ni burbuja SPI/CPI/CSI porque PV, EV y AC no están disponibles. Dibujar una tendencia o una burbuja con el BAC S/ 500 o porcentajes de historias sería una simulación no solicitada y metodológicamente inválida. Ver [reporte EVM](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_1_0_0.md).

| Vista solicitada | Estado al corte | Dato faltante |
|---|---|---|
| Tendencia PV/EV/AC | No calculable | Línea base por periodo, aceptación y gastos reales |
| Burbuja SPI/CPI/CSI | No calculable | SPI/CPI válidos y definición de CSI |
| Flujo acumulado | No disponible | Histórico fechado por estado de Jira/Kanban |

## Flujo acumulado y capacidad

No hay exportación o captura local fechada de Jira/Kanban que permita derivar un flujo acumulado real. La siguiente visualización es una **brecha de evidencia**, no un gráfico sintético:

| Fecha | Por hacer | En progreso | Hecho/aceptado | Fuente |
|---|---:|---:|---:|---|
| No disponible al corte | No disponible | No disponible | No disponible | Requiere historial real de Jira/Kanban |

Para completar el tablero, capturar o exportar el histórico de estados por fecha, conservar el filtro del tablero y documentar si “Hecho” significa aceptación de Product Owner o solo terminación técnica.

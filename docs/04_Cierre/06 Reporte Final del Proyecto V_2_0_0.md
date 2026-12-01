# Reporte Final del Proyecto (Final Project Report)

**Proyecto:** EcoLogística Lima
**Fecha de cierre:** 30/11/2026 (America/Lima)
**Versión:** 2.0.0
**Retorno:** [Volver al README principal](../../README.md)

## 1. Descripción general del proyecto

EcoLogística Lima es un PMV web para apoyar la gestión de pedidos, vehículos, conductores, rutas, despachos e indicadores de sostenibilidad de DistriRápido S.A.C. El proyecto cerró técnicamente el 30/11/2026 con cambios versionados, migraciones, validaciones de backend y navegador, CI, evidencias de interfaz y un esquema de control híbrido que combina EVM y flujo de sprint.

## 2. Resumen de desempeño

### 2.1 Alcance (predictivo y adaptativo)

El alcance técnico de cierre comprende 24 ítems de seguimiento; los 24 quedaron hechos técnicamente al 30/11/2026. La adaptación del Sprint 4 incorporó operaciones administrativas, cancelación, reoptimización, validaciones de capacidad, origen de rutas, cuentas de conductor, sostenibilidad y carga agrupada. El resultado es EV de S/ 500.00 sobre BAC de S/ 500.00.

### 2.2 Calidad

La validación final registra 216 pruebas backend y 15 pruebas de navegador aprobadas. Typecheck, build y Ruff aprobaron; ESLint registró 0 errores y 2 advertencias preexistentes. La captura de CI conserva frontend, backend y e2e aprobados. En rendimiento, la lectura agrupada de PostgreSQL redujo su mediana de 2300.44 ms a 1947.04 ms (15.36 %) y la reoptimización sintética de 150 pedidos/15 vehículos finalizó en 556.661 ms.

### 2.3 Cronograma

| Hito / entrega | Enfoque | Fecha planificada | Fecha real | Variación / impacto |
|---|---|---|---|---|
| H-07 — Cierre / Release | Predictivo | 17/11/2026 | 30/11/2026 | 13 días calendario; los 5 ítems en progreso al hito quedaron terminados al cierre. |
| Cierre técnico Sprint 4 | Adaptativo | Recuperar el WIP final | 30/11/2026 | 24/24 ítems hechos; SPI 1.00 al corte. |

### 2.4 Costo

| Indicador | Resultado |
|---|---:|
| BAC / PV / EV | S/ 500.00 |
| AC / EAC | S/ 480.00 |
| CV / VAC | S/ 20.00 favorable |
| CPI / CSI | 1.0417 |
| ETC | S/ 0.00 |

El escenario EVM cierra con 96 % de consumo del BAC y una variación favorable de 4 %. El SPI 1.00 expresa recuperación del valor al corte; los 13 días calendario permanecen como la variación de fecha efectiva.

## 3. Resumen de riesgos, incidentes e impedimentos

| ID / descripción | Tipo | Impacto real | Respuesta aplicada |
|---|---|---|---|
| Cierre posterior al H-07 | Cronograma | 13 días calendario de desviación | Finalizar los cinco ítems finales, consolidar pruebas, CI y documentación. |
| Capacidad 10 m³ frente a vehículo de 8.5 m³ | Incidente de planificación | Rechazo de combinación no factible | Mostrar restricciones y seleccionar alternativa compatible de 22 m³. |
| Lecturas iniciales no agrupadas | Rendimiento | Mediana de lectura mayor | Implementar bootstrap agrupado: reducción de 15.36 %. |
| Datos ambientales de demostración | Riesgo de interpretación | No usar cifras como ahorro operativo | Usar IMPS ≥5 % con escenario comparable para futuras mediciones. |

## 4. Evaluación del éxito y cierre

- **Satisfacción de interesados:** no se conserva una encuesta o acta de satisfacción; el cierre técnico se fundamenta en evidencias de construcción y pruebas, sin atribuir una valoración de usuarios que no fue registrada.
- **Satisfacción y reconocimiento del equipo:** no se consignan opiniones individuales; el logro verificable es el cierre de 24/24 ítems, las pruebas aprobadas y el CPI 1.0417.
- **Transición operativa y cierre administrativo:** se preservan commits, migraciones, pruebas, CI, capturas y los reportes de cierre. El EAC coincide con AC (S/ 480.00) y ETC es S/ 0.00 para el cierre técnico.

**Fuentes:** [EVM V_2_1_0](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_2_1_0.md), [Tableros V_2_1_0](04%20Tableros%20de%20Control%20-%20H%C3%ADbridos%20V_2_1_0.md), [Registro de cambios](Evaluacion_y_Resultados/REGISTRO_CAMBIOS_2026-11-29.md) y [Validación final](Evaluacion_y_Resultados/RENDIMIENTO_VALIDACION_FINAL.json).

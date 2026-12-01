# 03. Reporte de Análisis de Valor Ganado — EVM

**Fecha de corte:** 2026-11-30 (America/Lima)  
**Versión:** 1.0.0  
**Retorno:** [README del repositorio](../../README.md)

## Conclusión EVM al corte

No es metodológicamente válido calcular PV, EV, AC, SPI, CPI, EAC, ETC ni VAC al corte. El [presupuesto](../02_Planficacion/04.%20Presupuesto%20del%20proyecto%20V_1_0_1.md) aporta un BAC documental directo de **S/ 500**, pero no una línea base distribuida por hito/paquete ni gastos reales.

| Métrica | Definición | Dato disponible | Resultado al corte | Clasificación / razón |
|---|---|---|---|---|
| BAC | Presupuesto total aprobado | S/ 500 de gasto directo documental | S/ 500 documental | Histórico/intermedio; no es AC |
| PV | Valor planificado hasta la fecha de corte | No hay línea base por paquete/hito ni fechas reales | No disponible al corte | Pendiente/no verificable |
| EV | Valor del trabajo aceptado al corte | Estados de Sprint 4 no están aceptados formalmente | No disponible al corte | Pendiente/no verificable |
| AC | Costo realmente incurrido | No hay comprobantes ni conciliación | No disponible al corte | Pendiente/no verificable |
| SV / SPI | EV−PV / EV÷PV | EV y PV no disponibles | No calculable | Evita una cifra inventada |
| CV / CPI | EV−AC / EV÷AC | EV y AC no disponibles | No calculable | Evita tratar valorización como gasto |
| EAC / ETC / VAC | Pronóstico final de costo | Sin CPI ni AC | No calculable | Sin base de pronóstico trazable |

## Datos requeridos para completar EVM

1. Fechas reales de hitos y fecha de corte aprobada.
2. Línea base de trabajo/costo por hito o paquete de trabajo para PV.
3. Trabajo aceptado por corte para EV, vinculado a criterios y evidencia.
4. Gastos reales comprobables para AC.

## Lectura de control no financiera

El [Acta](../01_Inicio/02.%20Acta%20de%20constituci%C3%B3n%20V_1_0_1.md) define la fecha objetivo de release 2026-11-17 y el historial Git verifica el cierre técnico del Sprint 4 el 2026-11-30. Este resultado permite confirmar la conclusión del desarrollo, pero no genera EV por sí solo: falta una línea base presupuestada por paquete y criterio de valoración aprobado. Sirve para priorizar la recolección de datos, no para generar índices.

## Plantilla de carga posterior

| Paquete/hito | Fecha base | Presupuesto base | % aceptado | EV | Gasto comprobado | AC | Fuente |
|---|---|---:|---:|---:|---:|---:|---|
| No disponible al corte | Pendiente | Pendiente | Pendiente | No calculable | Pendiente | No calculable | Requiere evidencia indicada |

Al contar con esos datos, el cálculo deberá registrar fórmulas, fecha de extracción y aprobador; no debe mezclar costos demostrativos, historial de pruebas o valores ambientales con EVM.

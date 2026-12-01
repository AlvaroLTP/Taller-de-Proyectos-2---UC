# 03. Reporte de Análisis de Valor Ganado — EVM

**Proyecto:** Ecologística  
**Fecha de corte:** 30/11/2026 (America/Lima)  
**Versión:** 2.1.0 

> Base de lectura: BAC documental de S/ 500 y fechas de cierre verificadas en el repositorio. La distribución por sprint, valorización de entregables y costos son supuestos de trabajo para la exposición; no constituyen gastos conciliados ni aceptación formal. Se adopta una línea base de cuatro paquetes de S/ 125 cada uno.

## 1. Estado general

| Concepto | Resultado |
|---|---|
| BAC (presupuesto hasta la conclusión) | S/ 500.00 |
| Fecha objetivo | 17/11/2026 |
| Cierre técnico | 30/11/2026 |
| Desviación temporal | 13 días calendario |
| Estado | Desarrollo concluido técnicamente; desempeño financiero favorable bajo los supuestos adoptados |

## 2. Comparación del periodo actual y acumulados

Periodo actual: 18–30 de noviembre; periodo anterior: acumulado hasta el 17 de noviembre. Importes en soles.

| Indicador | Periodo actual | Acumulado actual | Acumulado anterior |
|---|---:|---:|---:|
| PV — valor planificado | 0 | 500 | 500 |
| EV — valor ganado | 50 | 500 | 450 |
| AC — costo real del escenario | 40 | 480 | 440 |
| SV = EV − PV | 50 | 0 | -50 |
| CV = EV − AC | 10 | 20 | 10 |
| SPI = EV / PV | No definido (PV=0) | 1.0000 | 0.9000 |
| CPI = EV / AC | 1.2500 | 1.0417 | 1.0227 |

El periodo actual recupera S/ 50 de trabajo valorizado que estaba pendiente a la fecha objetivo, con un costo considerado de S/ 40. No se agrega PV porque la línea base terminaba el 17/11.

## 3. Tendencia acumulada

| Corte | PV | EV | AC |
|---|---:|---:|---:|
| Inicio | 0 | 0 | 0 |
| Sprint 1 | 125 | 115 | 110 |
| Sprint 2 | 250 | 235 | 225 |
| Sprint 3 | 375 | 350 | 340 |
| 17/11 | 500 | 450 | 440 |
| 30/11 | 500 | 500 | 480 |

![Tendencia EVM](ecologistica_graficos/evm.png)

## 4. Interpretación de indicadores al cierre

- **SV:** 500 − 500 = S/ 0. El valor ganado alcanza el plan; no elimina los 13 días de retraso.
- **CV:** 500 − 480 = S/ 20. Diferencia favorable equivalente al 4 % del BAC.
- **SPI:** 500 / 500 = 1.00. Se alcanza el valor previsto; al 17/11 era 0.90, señal de atraso. El SPI del último periodo no está definido por división entre cero.
- **CPI:** 500 / 480 = 1.0417. Por cada sol de costo se obtiene S/ 1.04 de valor presupuestado.

![Variaciones](ecologistica_graficos/variaciones.png)

## 5. Porcentajes respecto al BAC

| Métrica | Fórmula | Periodo actual (incremento) | Acumulado actual | Acumulado anterior |
|---|---|---:|---:|---:|
| Planificado | PV/BAC × 100 | 0 % | 100 % | 100 % |
| Ganado | EV/BAC × 100 | 10 % | 100 % | 90 % |
| Gastado | AC/BAC × 100 | 8 % | 96 % | 88 % |

![Avance](ecologistica_graficos/medidores.png)

## 6. Estimación a la conclusión (EAC)

Se utilizan índices sin redondear. BAC = 500, EV = 500, AC = 480, CPI = 500/480, SPI = 1.

| Método | Sustitución al cierre | EAC al cierre | EAC al 17/11 |
|---|---|---:|---:|
| BAC / CPI | 500 / (500/480) | S/ 480.00 | S/ 488.89 |
| BAC / (CPI × SPI) | 500 / [(500/480) × 1] | S/ 480.00 | S/ 543.21 |
| AC + [(BAC − EV)/(CPI × SPI)] | 480 + [0 / ((500/480) × 1)] | S/ 480.00 | S/ 494.32 |

**Selección:** tercera fórmula, porque incorpora el costo acumulado y el trabajo restante, ajustado por eficiencia de costo y cronograma. Al 17/11 permitía estimar el costo del trabajo pendiente; al cierre, BAC − EV = 0 y las tres fórmulas coinciden. La segunda es una sensibilidad más conservadora cuando se penaliza todo el presupuesto por el atraso.

- ETC = EAC − AC = S/ 0.
- VAC = BAC − EAC = S/ 20 (4 % favorable).

## 7. Conclusión

El escenario de cierre alcanza el 100 % del valor planificado con 96 % del presupuesto, CPI 1.04 y SPI 1.00, conservando la desviación temporal de 13 días. El cierre técnico se sustenta en Git; la interpretación financiera corresponde a los supuestos declarados.

**Fuente documental:** [Reporte EVM original](https://github.com/AlvaroLTP/Taller-de-Proyectos-2---UC/blob/main/docs/04_Cierre/03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_1_0_0.md).

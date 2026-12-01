# Diagnóstico inicial — Sprint 4

Fecha: 29/11/2026 (America/Lima). Inspección anterior a las correcciones.

Se recorrieron Frontend, Backend, migraciones Supabase, pruebas, scripts, openspec y documentación de revisiones anteriores. No hay AGENTS.md aplicable. La descarga no permite consultar un historial Git válido (`git status`: cannot change to C:/Users/Usuario); no se presupone qué archivos están versionados.

## Arquitectura y datos

- React 18, TypeScript, Vite 7, Tailwind; rutas de administración y conductor, contexto global, servicios HTTP con token Supabase.
- FastAPI, Pydantic, SQLAlchemy async/asyncpg. CRUD de clientes, pedidos, vehículos y conductores; planificación, validación, estados, tráfico, parámetros y notificaciones. Autenticación remota y autorización por rol/asignación.
- Tablas: clients → orders; drivers ↔ vehicles; routes → driver/vehicle; orders → route/driver; parameters, notifications y profiles → auth.users/driver. Stops se duplica como JSON de la planificación. Migraciones canónicas Supabase; Alembic sin versiones. No se encontró extensión ni columna PostGIS.
- El motor existente es una heurística determinista por ventanas/prioridad. Calcula Haversine entre paradas; omite depósito/carreteras/GPS. Es una estimación, no una distancia recorrida medida. Conservaremos este motor y sus restricciones.
- Sprints anteriores: CRUD, preferencias/restricciones, disponibilidad, despacho, seguimiento y acceso del conductor. La suite inicial de 110 pruebas pasa.

## Hallazgos

| Historia | Diagnóstico inicial |
|---|---|
| US-015 | Endpoint y modal reales; recalculan la misma ruta sin versiones persistentes. No incorpora nuevos pedidos, rechaza cancelados y no permite editar pedidos ya planificados. Motivo/fecha solo vuelven en la respuesta. |
| US-021 | Pantalla sin periodo, comparación ni descarga. Agregaciones en navegador, varias descargas repetidas de tablas completas. |
| US-022 | Tarifas fijas sin respaldo (16.5/18.5/8.5 por litro; 0.85/km). Cumplimiento sin umbral configurado. |
| US-023 | Motor guarda distancia × factor del vehículo, pero no conserva origen/factor/metodología. Frontend añade equivalencias y ahorros con constantes. No existen mediciones GPS/combustible real. |
| US-024 | Iniciativas, costos, porcentajes y absorción prefijados; mezcla reducción con compensación y muestra emisiones netas sin ejecución acreditada. |

La migración histórica `20261116144843_20261116000001_generate_simulated_routes.sql.sql` inserta distancias y estados de demostración y actualiza pedidos. No debe aplicarse como migración productiva ni considerarse evidencia real. Se preserva el archivo histórico.

## Verificación inicial ejecutada

- pytest con cobertura: **110 aprobadas**, 1 advertencia de deprecación Starlette/httpx; cobertura 76%.
- npm run check: TypeScript pasa y lint pasa con 2 advertencias existentes. Build bloqueado por resolución esbuild en sandbox; `npm run build` fuera de sandbox pasa (1661 módulos, 2.55 s).
- Docker CLI existe pero el daemon no está disponible. No se ejecutaron migraciones ni escrituras remotas. Las pruebas actuales usan SQLite e identidad de ensayo.
- Existen node_modules, .venv, dist y resultados temporales locales; node_modules/.venv/dist/.env figuran en .gitignore. No se eliminan dependencias de desarrollo necesarias. La historia SQL de perfiles contiene cuentas de demostración de contraseña compartida ya advertidas en README.

## Correcciones autorizadas previstas

1. Conservar contratos anteriores, extender reoptimización con cambios validados, incorporación explícita de pedidos, recursos alternativos e historial de éxito/fallo. Transacción que preserva el plan anterior si no hay solución.
2. Backend ambiental único: periodos y comparación, costos/umbrales/factores documentados configurables, ausencia explícita de parámetros, propuesta de compensación trazable sin afirmar ejecución.
3. Persistencia aditiva con migración separada, consumidores frontend y pruebas de backend/navegador. Reducir consultas duplicadas y mantener controles de seguridad.
4. Informe final con resultados efectivamente ejecutados y bloqueos. No certificar PostGIS, RLS remoto, disponibilidad ni rendimientos productivos a partir de pruebas locales.

# Optimización de carga de módulos — 29/11/2026

La carga inicial de la aplicación pasa de ocho solicitudes de FastAPI a una. Los módulos comparten esa carga durante la navegación y las operaciones actualizan el registro recibido del servidor o consultan únicamente los conjuntos afectados.

| Operación | Solicitudes anteriores | Solicitudes actuales |
| --- | --- | --- |
| Carga inicial | 8 lecturas, incluido un reporte ambiental no utilizado | 1 lectura agrupada |
| Crear cliente, conductor, vehículo o pedido | Escritura y lectura de todo el listado | Solo escritura, con respuesta del servidor |
| Editar pedido pendiente sin asignación | Escritura y 8 lecturas generales | Solo escritura |
| Registrar resultado de una entrega asignada | Escritura y 8 lecturas generales | Escritura y lectura de rutas |
| Generar o reoptimizar rutas | Escritura y 8 lecturas generales | Escritura y lectura agrupada de pedidos, rutas y recursos |
| Guardar parámetros / leer notificaciones | Escritura y lectura repetida | Solo escritura y actualización local |

Los recuentos corresponden a solicitudes del navegador a FastAPI. La autenticación de Supabase conserva su verificación de usuario y perfil en cada petición del backend.

## Implementación

GET /api/v1/bootstrap permite solicitar vehículos, conductores, clientes, pedidos, rutas, parámetros y notificaciones. PostgreSQL los devuelve con subconsultas agregadas en una única sentencia y un único viaje a la base, con un snapshot consistente. Se reutilizan los filtros de alcance por rol y se proyectan únicamente los campos de los contratos de respuesta. SQLite conserva los cargadores existentes para las pruebas aisladas.

La API reutiliza conexiones HTTPS para verificar identidades, sin almacenar resultados de autorización. Los GET simultáneos idénticos del frontend comparten solo la solicitud en curso; los cambios, errores, cierre de sesión y cambios de rol permiten lecturas nuevas. Los datos siguen protegidos por Cache-Control: no-store. Versiones por conjunto de datos y una clave de usuario/rol/conductor impiden aplicar respuestas antiguas después de cambios o de sesión.

Se derivan los horarios de los conductores a partir de su estado actualizado. Se mantiene la carga diferida de páginas, se habilita la precompilación normal de los iconos en Vite y se comprimen respuestas grandes mediante gzip.

## Evidencia

- 216 pruebas backend aprobadas; typecheck, Ruff, ESLint y build aprobados. ESLint conserva dos avisos previos de Fast Refresh.
- 15 pruebas Chrome aprobadas en 46.0 s en el entorno aislado. Se verificaron 15 pantallas de operaciones, una sola lectura inicial, ninguna repetición del bootstrap al navegar y ningún reporte ambiental global innecesario.
- La prueba de dos entregas retrasa deliberadamente una respuesta anterior y confirma que el progreso se mantiene en dos completadas. También se verificó que crear un vehículo no vuelve a descargar el listado.
- Las lecturas reales agrupadas y anteriores coincidieron para administrador, operador y conductor. La comprobación utiliza el rol SQL del backend, en modo lectura; no representa una prueba de login remoto ni de RLS con cuentas nuevas.
- Tres mediciones reales de lecturas a PostgreSQL dieron medianas de 2300.44 ms antes y 1947.04 ms después (aproximadamente 15.4% menos). Se excluyen HTTP y autenticación; no son p95 ni una garantía de latencia bajo carga. Las cifras del navegador corresponden al proveedor de identidad y base aislados.
- El backend se reinició y /health/ready y el frontend local respondieron 200. Las acciones sobre PostgreSQL realizadas para esta optimización fueron de solo lectura.

Archivos de evidencia: RENDIMIENTO_CARGA_AGRUPADA.json, RENDIMIENTO_DATOS_Y_ROLES.json y RENDIMIENTO_VALIDACION_FINAL.json. Los scripts benchmark-module-loading.py y verify-bootstrap-data.py permiten repetir la medición y comparación autorizadas. El tiempo de la primera carga continúa dependiendo de la conexión con Supabase y del volumen de datos solicitado.

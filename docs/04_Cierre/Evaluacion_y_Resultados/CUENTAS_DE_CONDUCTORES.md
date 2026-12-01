# Cuentas de acceso para conductores

**Estado al finalizar el 29/11/2026:** el usuario configuró la clave administrativa y Supabase la aceptó mediante una consulta de lectura con HTTP 200. Se reinició el backend para cargarla. La mención posterior a clave pendiente y el JSON de verificación corresponden a la etapa inicial. Ver el [registro consolidado](REGISTRO_CAMBIOS_2026-11-29.md) para el estado completo de la jornada.

El administrador puede registrar conductor y cuenta juntos en Conductores → Nuevo conductor. La opción Crear cuenta de acceso del chofer está activada inicialmente; requiere correo, contraseña de 8–128 caracteres y confirmación. Desactivarla crea solo la ficha operativa. Los operadores siguen pudiendo gestionar fichas; crear cuentas está reservado al administrador.

Para conductores existentes sin cuenta, la columna Acceso muestra Sin cuenta y la acción Crear cuenta de acceso abre el formulario de credenciales. Una cuenta ya vinculada no se puede volver a crear desde esa acción. No se modifican contraseñas ni roles de cuentas existentes al encontrar correos duplicados.

## Configuración del servidor

Se necesita SUPABASE_SERVICE_ROLE_KEY en Backend/.env, del mismo proyecto que SUPABASE_URL. La plantilla Backend/.env.example contiene el campo vacío. No usar prefijo VITE ni colocar la clave en el navegador. Tras configurarla, reiniciar el backend con scripts/start-backend.ps1 -Background -Restart. No hace falta ejecutar un query ni una migración: se utiliza la tabla public.profiles ya existente.

La API administrativa de Supabase crea el usuario y confirma su correo para permitir el ingreso inmediato con la contraseña elegida por el administrador. No se envía invitación ni correo desde esta función. El perfil público se vincula al conductor con rol driver fijado por el servidor; el cliente no puede elegir otro rol. No cambia la sesión del administrador y el chofer inicia sesión por la pantalla de acceso habitual.

Referencias oficiales: [createUser](https://supabase.com/docs/reference/javascript/auth-admin-createuser) y [implementación del cliente administrativo](https://github.com/supabase/supabase-js/blob/master/packages/core/auth-js/src/GoTrueAdminApi.ts).

## Persistencia y errores

POST /api/v1/drivers/ acepta account opcional. POST /api/v1/drivers/{id}/account crea acceso para una ficha existente; ambos exigen administrador cuando hay creación de cuenta. Los datos de perfil y conductor se guardan en una transacción SQL. Se comprueban restricciones de la ficha antes de crear la identidad remota.

Si falla la vinculación SQL se revierte esa transacción y se intenta eliminar exclusivamente la identidad recién creada por la misma petición. Si falla la compensación se informa al administrador y se registra solo el identificador del usuario para su revisión. Un timeout de creación puede dejar un resultado remoto incierto: el mensaje exige revisar Supabase antes de reintentar. No se promete una transacción distribuida entre Auth y PostgreSQL.

La contraseña se transmite a Supabase Auth desde el backend; no se almacena en tablas operativas, perfiles, localStorage ni respuestas de la API. Los errores de validación no devuelven el cuerpo enviado. Las claves se mantienen como SecretStr en la configuración. Un conductor sin perfil válido y driver_id no supera la verificación de sesión existente.

Las pruebas utilizan solo identidades y bases aisladas. No se crearon usuarios reales para comprobar esta funcionalidad; su habilitación real depende de configurar la clave del servidor.

Verificación del 29/11/2026: 198 pruebas backend y 13 pruebas Chrome aprobadas, incluyendo creación de ficha/cuenta, creación de acceso para ficha existente, inicio de sesión del nuevo chofer, alcance de sus entregas y conservación de la sesión del administrador. Typecheck, ESLint (dos avisos previos), build y Ruff aprobados. El backend se reinició y health/ready respondió 200. En la base real se comprobó únicamente lectura de perfiles: la clave administrativa aún no está configurada. Evidencia: CUENTAS_DE_CONDUCTORES_VERIFICACION.json.

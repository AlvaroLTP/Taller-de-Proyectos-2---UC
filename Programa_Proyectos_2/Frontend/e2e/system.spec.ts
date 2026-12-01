import { expect, test, type Page } from '@playwright/test';

async function login(page: Page, role = 'admin') {
  await page.goto('/');
  await page.getByLabel('Email', { exact: true }).fill(`${role}@e2e.local`);
  await page.getByLabel('Contraseña', { exact: true }).fill('e2e-password');
  await page.getByRole('button', { name: 'Ingresar', exact: true }).click();
  await expect(page.getByRole('navigation')).toBeVisible();
}

test('nuevo pedido muestra Pendiente y conserva el estado al guardar y editar', async ({ page, request }) => {
  const session = await request.post('http://127.0.0.1:8011/auth/v1/token', { data: { email: 'admin@e2e.local', password: 'e2e-password' } });
  const headers = { Authorization: `Bearer ${(await session.json()).access_token}` };
  const client = await request.post('http://127.0.0.1:8011/api/v1/clients/', { headers, data: { name: 'Cliente estado inicial', phone: '999111222', street: 'Av. Lima', district: 'Lima', lat: -12.04, lng: -77.03 } });
  expect(client.ok(), await client.text()).toBeTruthy();
  const { id: clientId } = await client.json();
  await login(page);
  await page.goto('/orders');
  await page.getByRole('button', { name: 'Nuevo pedido', exact: true }).click();
  const dialog = page.getByRole('dialog');
  const status = dialog.getByLabel('Estado', { exact: true });
  await expect(status).toHaveValue('Pendiente');
  await expect(status).toHaveAttribute('readonly', '');
  await expect(dialog.getByRole('combobox', { name: 'Estado', exact: true })).toHaveCount(0);
  await dialog.getByLabel('Código', { exact: false }).fill('E2E-ESTADO-INICIAL');
  await dialog.getByLabel('Cliente', { exact: false }).selectOption(clientId);
  const saved = page.waitForResponse(response => response.url().endsWith('/orders/') && response.request().method() === 'POST');
  await dialog.getByRole('button', { name: 'Registrar pedido', exact: true }).click();
  const response = await saved;
  expect(response.status(), await response.text()).toBe(201);
  expect((await response.json()).status).toBe('pending');
  await expect(dialog).toHaveCount(0);
  await page.reload();
  const row = page.getByRole('row').filter({ hasText: 'E2E-ESTADO-INICIAL' });
  await expect(row).toContainText('Pendiente');
  await row.getByTitle('Editar', { exact: true }).click();
  await expect(dialog.getByLabel('Estado', { exact: true })).toHaveValue('Pendiente');
  await dialog.getByLabel('Peso (kg)', { exact: true }).fill('25');
  const updated = page.waitForResponse(response => response.url().includes('/orders/') && response.request().method() === 'PATCH');
  await dialog.getByRole('button', { name: 'Guardar cambios', exact: true }).click();
  const updateResponse = await updated;
  expect(updateResponse.ok(), await updateResponse.text()).toBeTruthy();
  await expect(dialog).toHaveCount(0);
  await expect(row).toContainText('25kg');
  await row.getByTitle('Eliminar', { exact: true }).click();
  await page.getByRole('button', { name: 'Confirmar', exact: true }).click();
  await expect(row).toHaveCount(0);
});

test('operaciones administrativas permiten eliminar, editar pedidos en ruta y cancelar una ruta iniciada', async ({ page, request }) => {
  const auth = await request.post('http://127.0.0.1:8011/auth/v1/token', { data: { email: 'admin@e2e.local', password: 'e2e-password' } });
  const headers = { Authorization: `Bearer ${(await auth.json()).access_token}` };
  const create = async (resource: string, data: Record<string, unknown>) => {
    const response = await request.post(`http://127.0.0.1:8011/api/v1/${resource}/`, { headers, data });
    expect(response.status(), await response.text()).toBe(201); return response.json();
  };
  const client = await create('clients', { name: 'Cliente bloqueo operativo', phone: '999111222', street: 'Av. Lima', district: 'Lima' });
  const driver = await create('drivers', { name: 'Conductor bloqueo operativo', dni: '23456789', phone: '999111222', license: 'BLOCK-LIC' });
  const vehicle = await create('vehicles', { code: 'E2E-BLOCK-V', plate: 'BLK-123', type: 'Van', brand: 'Test', model: 'Test', capacity_kg: 1000, capacity_m3: 10, consumption_km_per_l: 10, emissions_per_km: 0.2 });
  const order = await create('orders', { code: 'E2E-PEDIDO-EN-RUTA', client_id: client.id, phone: '999111222', street: 'Av. Lima', district: 'Lima', lat: -12.04, lng: -77.03, delivery_date: '2026-11-29', time_window_start: '09:00', time_window_end: '12:00', weight_kg: 10, volume_m3: 1 });
  const second = await create('orders', { code: 'E2E-EDITAR-EN-RUTA', client_id: client.id, phone: '999111222', street: 'Av. Lima', district: 'Lima', lat: -12.04, lng: -77.02, delivery_date: '2026-11-29', time_window_start: '09:00', time_window_end: '12:00', weight_kg: 10, volume_m3: 1 });
  const payload = { date: order.delivery_date, order_ids: [order.id, second.id], driver_ids: [driver.id], vehicle_ids: [vehicle.id] };
  const plan = await request.post('http://127.0.0.1:8011/api/v1/routes/generate', { headers, data: payload });
  const route = (await plan.json()).routes[0];
  expect(route).toBeTruthy();
  const dispatched = await request.put(`http://127.0.0.1:8011/api/v1/routes/${route.id}/status`, { headers, data: { status: 'in_route' } });
  expect(dispatched.ok(), await dispatched.text()).toBeTruthy();
  await login(page);
  await page.goto('/orders');
  const row = page.getByRole('row').filter({ hasText: order.code });
  await expect(row).toContainText('En ruta');
  await expect(row.getByTitle('Eliminar', { exact: true })).toBeEnabled();
  await row.getByTitle('Eliminar', { exact: true }).click();
  const dialog = page.getByRole('dialog');
  await dialog.getByLabel('Motivo de la eliminación administrativa', { exact: true }).fill('Pedido de ensayo retirado de la ruta');
  const deleted = page.waitForResponse(r => r.url().endsWith(`/orders/${order.id}/administrative`) && r.request().method() === 'DELETE');
  await dialog.getByRole('button', { name: 'Confirmar', exact: true }).click();
  expect((await deleted).ok()).toBeTruthy();
  await expect(row).toHaveCount(0);
  const secondRow = page.getByRole('row').filter({ hasText: second.code });
  await secondRow.getByTitle('Ver', { exact: true }).click();
  await expect(dialog.getByRole('button', { name: 'Editar', exact: true })).toBeEnabled();
  await dialog.getByRole('button', { name: 'Editar', exact: true }).click();
  await dialog.getByLabel('Motivo de la edición administrativa', { exact: true }).fill('Corrección de peso del ensayo');
  await dialog.getByLabel('Peso (kg)', { exact: true }).fill('25');
  const edited = page.waitForResponse(r => r.url().endsWith(`/orders/${second.id}/administrative`) && r.request().method() === 'PATCH');
  await dialog.getByRole('button', { name: 'Guardar cambios', exact: true }).click();
  const editResponse = await edited;
  expect(editResponse.ok(), await editResponse.text()).toBeTruthy();
  await expect(secondRow).toContainText('Pendiente');
  const cancelled = await request.get(`http://127.0.0.1:8011/api/v1/routes/${route.id}`, { headers });
  expect((await cancelled.json()).status).toBe('cancelled');
  const replanned = await request.post('http://127.0.0.1:8011/api/v1/routes/generate', { headers, data: { ...payload, order_ids: [second.id] } });
  const nextRoute = (await replanned.json()).routes[0];
  expect(nextRoute).toBeTruthy();
  expect((await request.put(`http://127.0.0.1:8011/api/v1/routes/${nextRoute.id}/status`, { headers, data: { status: 'in_route' } })).ok()).toBeTruthy();
  await page.goto(`/routes/${nextRoute.id}`);
  await page.getByRole('button', { name: 'Cancelar ruta', exact: true }).click();
  await dialog.getByLabel('Motivo de cancelación', { exact: true }).fill('Fin del ensayo de cancelación');
  const cancellation = page.waitForResponse(r => r.url().endsWith(`/routes/${nextRoute.id}/cancel`));
  await dialog.getByRole('button', { name: 'Confirmar cancelación', exact: true }).click();
  const cancellationResponse = await cancellation;
  expect(cancellationResponse.ok(), await cancellationResponse.text()).toBeTruthy();
  await expect(page.getByText('Cancelada', { exact: true })).toBeVisible();
  const released = await request.get(`http://127.0.0.1:8011/api/v1/orders/${second.id}`, { headers });
  expect((await released.json()).route_id).toBeNull();
});

test('rechaza credenciales inválidas', async ({ page }) => {
  await page.goto('/');
  await page.getByLabel('Email', { exact: true }).fill('admin@e2e.local');
  await page.getByLabel('Contraseña', { exact: true }).fill('wrong-password');
  await page.getByRole('button', { name: 'Ingresar', exact: true }).click();
  await expect(page.getByText('Email o contraseña incorrectos')).toBeVisible();
  await expect(page.getByRole('navigation')).toHaveCount(0);
});

test('admin crea, actualiza y elimina un vehículo mediante FastAPI', async ({ page }) => {
  const errors: string[] = [];
  const reads: string[] = [];
  page.on('request', r => { if (r.method() === 'GET' && r.url().includes('/api/v1/')) reads.push(new URL(r.url()).pathname); });
  page.on('pageerror', error => errors.push(error.message));
  await login(page);
  await expect(page.getByRole('heading', { name: 'Panel de control', exact: true })).toBeVisible();
  const initialReadCount = reads.length;
  await page.getByRole('navigation').getByRole('button', { name: 'Vehículos', exact: true }).click();
  await page.getByRole('button', { name: 'Nuevo vehículo', exact: true }).click();
  const dialog = page.getByRole('dialog');
  await dialog.getByLabel('Código', { exact: false }).fill('E2E-V1');
  await dialog.getByLabel('Placa', { exact: false }).fill('E2E-123');
  await dialog.getByLabel('Tipo', { exact: false }).first().fill('Van');
  await dialog.getByLabel('Marca', { exact: false }).fill('Test');
  await dialog.getByLabel('Modelo', { exact: false }).fill('Inicial');
  await dialog.getByLabel('Capacidad de carga', { exact: false }).fill('1000');
  await dialog.getByLabel('Capacidad volumétrica', { exact: false }).fill('10');
  await dialog.getByRole('button', { name: 'Registrar vehículo', exact: true }).click();
  await expect(dialog).toHaveCount(0);
  const row = page.getByRole('row').filter({ hasText: 'E2E-V1' });
  await expect(row).toContainText('Inicial');
  expect(reads.length).toBe(initialReadCount);
  await row.getByTitle('Editar', { exact: true }).click();
  await dialog.getByLabel('Modelo', { exact: false }).fill('Actualizado');
  await dialog.getByRole('button', { name: 'Guardar cambios', exact: true }).click();
  await expect(row).toContainText('Actualizado');
  await page.reload();
  await expect(row).toContainText('Actualizado');
  await row.getByTitle('Eliminar', { exact: true }).click();
  await page.getByRole('button', { name: 'Confirmar', exact: true }).click();
  await expect(row).toHaveCount(0);
  expect(errors).toEqual([]);
});

test('todas las pantallas de operaciones se cargan sin errores de JavaScript', async ({ page }, testInfo) => {
  const errors: string[] = [];
  const initialReads: string[] = [];
  page.on('request', r => { if (r.method() === 'GET' && r.url().includes('/api/v1/')) initialReads.push(new URL(r.url()).pathname); });
  page.on('pageerror', error => errors.push(error.message));
  const started = Date.now();
  await login(page);
  await expect(page.getByRole('heading', { name: 'Panel de control', exact: true })).toBeVisible();
  const initialLoadMs = Date.now() - started;
  expect(initialReads).toEqual(['/api/v1/bootstrap']);
  const screens = [
    ['/dashboard', 'Dashboard'], ['/vehicles', 'Vehículos'], ['/orders', 'Pedidos'], ['/drivers', 'Conductores'],
    ['/clients', 'Clientes'], ['/availability', 'Disponibilidad'], ['/parameters', 'Parámetros operativos'],
    ['/restrictions', 'Restricciones y preferencias'], ['/planning', 'Planificación'], ['/routes', 'Rutas'],
    ['/monitoring', 'Monitoreo'], ['/dispatch', 'Despacho'], ['/tracking', 'Seguimiento'],
    ['/sustainability', 'Sostenibilidad'], ['/settings', 'Configuración'],
  ];
  for (const [path, label] of screens) {
    await page.getByRole('navigation').getByRole('button', { name: label, exact: true }).click();
    await expect(page).toHaveURL(new RegExp(`${path}$`));
    await expect(page.getByRole('navigation')).toBeVisible();
    await expect(page.locator('main').getByRole('heading').first()).toBeVisible();
    await expect(page.getByRole('button', { name: 'Reintentar', exact: true })).toHaveCount(0);
    if (path === '/dashboard' || path === '/monitoring') {
      await testInfo.attach(path.slice(1), { body: await page.screenshot({ fullPage: true }), contentType: 'image/png' });
    }
  }
  expect(errors).toEqual([]);
  expect(initialReads.filter(path => path === '/api/v1/bootstrap')).toHaveLength(1);
  expect(initialReads.some(path => path === '/api/v1/sustainability/metrics')).toBe(false);
  await testInfo.attach('module-loading-performance.json', { body: JSON.stringify({ initialLoadMs, initialApplicationReads: 1, modulesVisited: screens.length, repeatedBootstrapOnNavigation: 0, globalEnvironmentalMetricsRequests: 0 }), contentType: 'application/json' });
});

test('conductor tiene navegación limitada y API rechaza escrituras', async ({ page, request }) => {
  await login(page, 'driver');
  await expect(page.getByRole('navigation').getByRole('button', { name: 'Mi ruta', exact: true })).toBeVisible();
  await expect(page.getByRole('navigation').getByRole('button', { name: 'Vehículos', exact: true })).toHaveCount(0);
  await page.goto('/vehicles');
  await expect(page).toHaveURL(/dashboard/);
  const session = await request.post('http://127.0.0.1:8011/auth/v1/token', { data: { email: 'driver@e2e.local', password: 'e2e-password' } });
  const { access_token } = await session.json();
  const denied = await request.post('http://127.0.0.1:8011/api/v1/vehicles/', { headers: { Authorization: `Bearer ${access_token}` }, data: {} });
  expect(denied.status()).toBe(403);
});

test('muestra un fallo de API y permite reintentar', async ({ page }) => {
  await page.route('**/api/v1/bootstrap?**', route => route.fulfill({ status: 503, json: { detail: 'Servicio temporalmente no disponible' } }));
  await login(page);
  await expect(page.getByText(/No se pudieron cargar los datos/)).toBeVisible();
  await page.unroute('**/api/v1/bootstrap?**');
  await page.getByRole('button', { name: 'Reintentar', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Reintentar', exact: true })).toHaveCount(0);
  await expect(page.getByRole('heading', { name: 'Panel de control', exact: true })).toBeVisible();
});

test('planifica, despacha y confirma una entrega con cambio de sesión', async ({ page, request }) => {
  const auth = await request.post('http://127.0.0.1:8011/auth/v1/token', { data: { email: 'admin@e2e.local', password: 'e2e-password' } });
  const { access_token } = await auth.json();
  const headers = { Authorization: `Bearer ${access_token}` };
  const create = async (resource: string, data: Record<string, unknown>) => {
    const response = await request.post(`http://127.0.0.1:8011/api/v1/${resource}/`, { headers, data });
    expect(response.status(), await response.text()).toBe(201);
    return response.json();
  };
  const client = await create('clients', { name: 'E2E Destinatario', phone: '999111222', street: 'Av. Lima', district: 'Lima' });
  await create('vehicles', { code: 'E2E-PLAN', plate: 'PLN-001', type: 'Van', brand: 'Test', model: 'Plan', capacity_kg: 1000, capacity_m3: 10, consumption_km_per_l: 10, emissions_per_km: 0.2 });
  await create('orders', { code: 'E2E-PEDIDO', client_id: client.id, phone: '999111222', street: 'Av. Lima', district: 'Lima', lat: -12.04, lng: -77.03, delivery_date: '2026-11-16', time_window_start: '09:00', time_window_end: '12:00', weight_kg: 100, volume_m3: 1 });
  await login(page);
  await page.goto('/planning');
  await page.getByLabel('Fecha de planificación').fill('2026-11-16');
  await page.getByRole('checkbox', { name: /E2E-PEDIDO/ }).check();
  await page.getByRole('checkbox', { name: /E2E Driver/ }).check();
  await page.getByRole('checkbox', { name: /E2E-PLAN/ }).check();
  const generated = page.waitForResponse(response => response.url().endsWith('/routes/generate') && response.request().method() === 'POST');
  await page.getByRole('button', { name: 'Generar planificación', exact: true }).click();
  const planResponse = await generated;
  expect(planResponse.ok(), await planResponse.text()).toBeTruthy();
  const plan = await planResponse.json();
  expect(plan.valid).toBeTruthy();
  await expect(page.getByText('Rutas generadas', { exact: true })).toBeVisible();
  await page.getByRole('navigation').getByRole('button', { name: 'Despacho', exact: true }).click();
  await page.getByRole('button', { name: 'Iniciar', exact: true }).click();
  await page.getByRole('button', { name: 'Despachar', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Finalizar', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Cerrar sesión', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Ingresar', exact: true })).toBeVisible();
  await login(page, 'driver');
  await page.getByRole('navigation').getByRole('button', { name: 'Mis entregas', exact: true }).click();
  await page.getByRole('button', { name: 'OK', exact: true }).click();
  await expect(page.getByText('Entrega completada', { exact: true })).toBeVisible();
  await page.reload();
  await expect(page.getByText('E2E-PEDIDO', { exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: 'OK', exact: true })).toHaveCount(0);
  const orders = await request.get('http://127.0.0.1:8011/api/v1/orders/', { headers });
  expect((await orders.json()).find((order: { code: string }) => order.code === 'E2E-PEDIDO').status).toBe('delivered');
});

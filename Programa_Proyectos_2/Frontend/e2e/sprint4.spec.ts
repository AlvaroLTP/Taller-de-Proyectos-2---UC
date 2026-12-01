import { test, expect, type Page } from '@playwright/test';
import { readFile } from 'node:fs/promises';

async function login(page: Page) {
  await page.goto('/');
  await page.getByLabel('Email', { exact: true }).fill('admin@e2e.local');
  await page.getByLabel('Contraseña', { exact: true }).fill('e2e-password');
  await page.getByRole('button', { name: 'Ingresar', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Panel de control', exact: true })).toBeVisible();
}

test('Sprint 4: configura, modifica un pedido, reoptimiza, persiste, reporta y propone compensación', async ({ page, request }, testInfo) => {
  const errors: string[] = [];
  page.on('pageerror', error => errors.push(error.message));
  const auth = await request.post('http://127.0.0.1:8011/auth/v1/token', { data: { email: 'admin@e2e.local', password: 'e2e-password' } });
  const headers = { Authorization: `Bearer ${(await auth.json()).access_token}` };
  const create = async (resource: string, data: Record<string, unknown>) => {
    const response = await request.post(`http://127.0.0.1:8011/api/v1/${resource}/`, { headers, data });
    expect(response.status(), await response.text()).toBe(201); return response.json();
  };
  const client = await create('clients', { name: 'Sprint 4 Cliente', phone: '999111222', street: 'Av. Lima', district: 'Lima' });
  const driver = await create('drivers', { name: 'Sprint 4 Conductor', dni: '43218765', phone: '999111222', license: 'S4-LIC' });
  const vehicle = await create('vehicles', { code: 'S4-V', plate: 'S4-123', type: 'Van', brand: 'Ensayo', model: 'Prueba', capacity_kg: 1000, capacity_m3: 10, consumption_km_per_l: 10, emissions_per_km: 0.2 });
  const makeOrder = (code: string, lat: number, lng: number) => create('orders', { code, client_id: client.id, phone: '999111222', street: code, district: 'Lima', lat, lng, delivery_date: '2026-11-29', time_window_start: '09:00', time_window_end: '12:00', weight_kg: 100, volume_m3: 1 });
  const first = await makeOrder('S4-P1', -12.04, -77.03);
  const second = await makeOrder('S4-P2', -12.08, -77.01);
  const added = await makeOrder('S4-P3', -12.02, -77.05);
  await login(page);
  await page.goto('/sustainability');
  await page.getByRole('button', { name: 'Parámetros ambientales', exact: true }).click();
  await page.getByLabel('Fuente de emisión S4-V', { exact: true }).fill('Factor exclusivo de ensayo: 0.2 kg CO2/km');
  for (const [label, value] of [['Precio diesel (PEN/L)', '5'], ['Mantenimiento (PEN/km)', '1'], ['Cargo adicional (PEN/ruta)', '2'], ['Umbral de emisiones (kg CO₂/ruta)', '0.1']]) {
    await page.getByLabel(label, { exact: true }).fill(value);
    await page.getByLabel(`Fuente de ${label}`, { exact: true }).fill('Contrato exclusivo del ensayo automatizado');
  }
  await page.getByLabel('Objetivo de compensación (%)', { exact: true }).fill('80');
  await page.getByRole('button', { name: 'Agregar alternativa', exact: true }).click();
  for (const [label, value] of [['Nombre', 'Crédito de ensayo'], ['kg CO₂ por unidad', '1000'], ['Fuente del factor', 'Factor de prueba; no oferta real'], ['Horizonte de absorción o vigencia', 'Periodo de ensayo'], ['Precio PEN por unidad (opcional)', '40'], ['Fuente del precio', 'Precio de prueba']]) {
    await page.getByLabel(`${label} alternativa 1`, { exact: true }).fill(value);
  }
  const savedConfig = page.waitForResponse(r => r.url().endsWith('/sustainability/config') && r.request().method() === 'PUT');
  await page.getByRole('button', { name: 'Guardar parámetros ambientales', exact: true }).click();
  expect((await savedConfig).ok()).toBeTruthy();
  const generated = await request.post('http://127.0.0.1:8011/api/v1/routes/generate', { headers, data: { date: '2026-11-29', order_ids: [first.id, second.id], driver_ids: [driver.id], vehicle_ids: [vehicle.id] } });
  const route = (await generated.json()).routes[0];
  expect(route).toBeTruthy();
  await page.goto(`/routes/${route.id}`);
  await expect(page.getByRole('heading', { name: `Ruta ${route.code}`, exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Re-optimizar ruta', exact: true }).click();
  const dialog = page.getByRole('dialog');
  await dialog.getByLabel('Motivo del cambio operativo', { exact: true }).fill('Modificación, alta y cancelación de ensayo');
  await dialog.getByRole('checkbox', { name: 'Incorporar S4-P3', exact: true }).check();
  await dialog.locator('summary').filter({ hasText: 'S4-P1' }).click();
  await dialog.getByLabel('Peso S4-P1', { exact: true }).fill('150');
  await dialog.getByLabel('Longitud S4-P1', { exact: true }).fill('-77.06');
  await dialog.getByLabel('Prioridad S4-P1', { exact: true }).selectOption('high');
  await dialog.locator('summary').filter({ hasText: 'S4-P2' }).click();
  await dialog.getByLabel('Cancelar pedido S4-P2', { exact: true }).check();
  const replanned = page.waitForResponse(r => r.url().endsWith('/reoptimize') && r.request().method() === 'POST');
  await dialog.getByRole('button', { name: 'Confirmar re-optimización', exact: true }).click();
  const response = await replanned;
  expect(response.ok(), await response.text()).toBeTruthy();
  expect(response.request().postDataJSON().order_updates[first.id].weight_kg).toBe(150);
  await expect(page.getByRole('heading', { name: 'Resultado de re-optimización', exact: true })).toBeVisible();
  await page.getByRole('dialog').getByRole('button', { name: 'Cerrar', exact: true }).last().click();
  await expect(page.locator(`[data-order-id="${first.id}"]`)).toHaveAttribute('data-lng', '-77.06');
  await expect(page.locator(`[data-order-id="${second.id}"]`)).toHaveCount(0);
  await expect(page.locator(`[data-order-id="${added.id}"]`)).toHaveCount(1);
  await page.reload();
  await expect(page.locator(`[data-order-id="${first.id}"]`)).toHaveAttribute('data-lng', '-77.06');
  await expect(page.getByText('Versión actual: 2', { exact: true })).toBeVisible();

  // A failed request must keep route/version and edits unchanged.
  await page.getByRole('button', { name: 'Re-optimizar ruta', exact: true }).click();
  await dialog.getByLabel('Motivo del cambio operativo', { exact: true }).fill('Capacidad insuficiente de ensayo');
  await dialog.locator('summary').filter({ hasText: 'S4-P1' }).click();
  await dialog.getByLabel('Peso S4-P1', { exact: true }).fill('9999');
  const failed = page.waitForResponse(r => r.url().endsWith('/reoptimize'));
  await dialog.getByRole('button', { name: 'Confirmar re-optimización', exact: true }).click();
  expect((await failed).status()).toBe(409);
  await dialog.getByRole('button', { name: 'Cancelar', exact: true }).click();
  const persisted = await request.get(`http://127.0.0.1:8011/api/v1/orders/${first.id}`, { headers });
  expect((await persisted.json()).weight_kg).toBe(150);
  await expect(page.getByText('Versión actual: 2', { exact: true })).toBeVisible();

  await page.getByRole('button', { name: 'Iniciar preparación', exact: true }).click();
  const dispatched = page.waitForResponse(r => r.url().endsWith(`/routes/${route.id}/status`) && r.request().method() === 'PUT' && r.request().postDataJSON().status === 'in_route');
  await page.getByRole('button', { name: 'Iniciar ruta', exact: true }).click();
  const dispatchedResponse = await dispatched;
  expect(dispatchedResponse.ok(), await dispatchedResponse.text()).toBeTruthy();
  await expect(page.getByRole('button', { name: 'Finalizar ruta', exact: true })).toBeVisible();
  for (const order of [first, added]) {
    const delivered = await request.put(`http://127.0.0.1:8011/api/v1/orders/${order.id}/status`, { headers, data: { status: 'delivered' } });
    expect(delivered.ok(), await delivered.text()).toBeTruthy();
  }
  const finished = await request.put(`http://127.0.0.1:8011/api/v1/routes/${route.id}/status`, { headers, data: { status: 'finished' } });
  expect(finished.ok(), await finished.text()).toBeTruthy();
  await page.goto('/sustainability');
  await page.getByLabel('Desde', { exact: true }).fill('2026-11-29');
  await page.getByLabel('Hasta', { exact: true }).fill('2026-11-29');
  await expect(page.getByRole('cell', { name: `${route.code} / v2`, exact: true })).toBeVisible();
  await page.getByRole('tab', { name: 'Costos y cumplimiento', exact: true }).click();
  await expect(page.getByRole('cell', { name: 'Supera umbral', exact: true })).toBeVisible();
  await page.getByRole('tab', { name: 'Emisiones CO₂', exact: true }).click();
  await expect(page.getByText('Emisiones estimadas por ruta', { exact: true })).toBeVisible();
  const downloadPromise = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Descargar CSV', exact: true }).click();
  const download = await downloadPromise;
  const csv = await readFile((await download.path())!, 'utf8');
  expect(csv).toContain(route.code); expect(csv).toContain('TOTAL');
  await page.getByRole('tab', { name: 'Compensación de carbono', exact: true }).click();
  await expect(page.getByText('Propuesta de compensación — no ejecutada', { exact: true })).toBeVisible();
  await expect(page.getByText('Crédito de ensayo', { exact: true })).toBeVisible();
  await testInfo.attach('sprint4-compensacion', { body: await page.screenshot({ fullPage: true }), contentType: 'image/png' });
  expect(errors).toEqual([]);
});

test('reporte muestra carga, errores y permite reintentar sin datos obsoletos', async ({ page }) => {
  await login(page);
  let release!: () => void;
  const gate = new Promise<void>(resolve => { release = resolve; });
  await page.route('**/sustainability/report?**', async route => { await gate; await route.fulfill({ status: 503, json: { detail: 'Fallo ambiental de ensayo' } }); });
  await page.goto('/sustainability');
  await expect(page.getByText('Consultando reporte ambiental...', { exact: true })).toBeVisible();
  release();
  await expect(page.getByRole('alert')).toContainText('Fallo ambiental de ensayo');
  await page.unroute('**/sustainability/report?**');
  await page.getByRole('button', { name: 'Reintentar reporte', exact: true }).click();
  await expect(page.getByRole('tab', { name: 'Resumen', exact: true })).toBeVisible();
  await expect(page.getByText('Consultando reporte ambiental...', { exact: true })).toHaveCount(0);
});

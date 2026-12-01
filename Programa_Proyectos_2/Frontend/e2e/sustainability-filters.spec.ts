import { expect, test } from '@playwright/test';

test('reporte explica una ruta finalizada fuera del periodo y permite mostrar sus cálculos disponibles', async ({ page, request }) => {
  const base = 'http://127.0.0.1:8011/api/v1';
  const session = await request.post('http://127.0.0.1:8011/auth/v1/token', { data: { email: 'admin@e2e.local', password: 'e2e-password' } });
  const headers = { Authorization: `Bearer ${(await session.json()).access_token}` };
  const originalConfig = await (await request.get(`${base}/sustainability/config`, { headers })).json();
  expect((await request.put(`${base}/sustainability/config`, { headers, data: {} })).ok()).toBeTruthy();
  try {
    const create = async (resource: string, data: Record<string, unknown>) => {
      const result = await request.post(`${base}/${resource}/`, { headers, data });
      expect(result.status(), await result.text()).toBe(201);
      return result.json();
    };
    const client = await create('clients', { name: 'Cliente filtro ambiental', phone: '999111222', street: 'Av. Ensayo', district: 'Lima' });
    const driver = await create('drivers', { name: 'Conductor filtro ambiental', dni: '77889900', phone: '999111222', license: 'E2E-ENV-FILTER' });
    const vehicle = await create('vehicles', { code: 'E2E-ENV-FILTER', plate: 'ENV-456', type: 'Van', brand: 'Ensayo', model: 'Ensayo', capacity_kg: 1000, capacity_m3: 10, consumption_km_per_l: 10, emissions_per_km: 0.2 });
    const payload = { client_id: client.id, phone: '999111222', street: 'Av. Ensayo', district: 'Lima', lat: -12.04, lng: -77.03, delivery_date: '2026-11-30', time_window_start: '09:00', time_window_end: '12:00', weight_kg: 10, volume_m3: 1 };
    const first = await create('orders', { ...payload, code: 'ENV-FECHA-1' });
    const second = await create('orders', { ...payload, code: 'ENV-FECHA-2', lng: -77.01 });
    const generated = await request.post(`${base}/routes/generate`, { headers, data: { date: '2026-11-30', driver_ids: [driver.id], vehicle_ids: [vehicle.id], order_ids: [first.id, second.id] } });
    const plan = await generated.json();
    expect(plan.valid, JSON.stringify(plan.errors)).toBe(true);
    const route = plan.routes[0];
    expect((await request.put(`${base}/routes/${route.id}/status`, { headers, data: { status: 'in_route' } })).ok()).toBeTruthy();
    for (const order of [first, second]) {
      expect((await request.put(`${base}/orders/${order.id}/status`, { headers, data: { status: 'delivered' } })).ok()).toBeTruthy();
    }
    expect((await request.put(`${base}/routes/${route.id}/status`, { headers, data: { status: 'finished' } })).ok()).toBeTruthy();
    await page.goto('/');
    await page.getByLabel('Email', { exact: true }).fill('admin@e2e.local');
    await page.getByLabel('Contraseña', { exact: true }).fill('e2e-password');
    await page.getByRole('button', { name: 'Ingresar', exact: true }).click();
    await expect(page.getByRole('navigation')).toBeVisible();
    await page.goto('/sustainability');
    // The shared E2E host may already contain other finished routes on the 29th.
    await page.getByLabel('Desde', { exact: true }).fill('2026-11-28');
    await page.getByLabel('Hasta', { exact: true }).fill('2026-11-28');
    await expect(page.getByText('La última ruta finalizada tiene fecha 30/11/2026 y está fuera del periodo seleccionado.', { exact: true })).toBeVisible();
    await expect(page.getByText('Sin rutas en el filtro', { exact: true })).toHaveCount(2);
    const updated = page.waitForResponse(r => r.url().includes('/sustainability/report?') && r.url().includes('end=2026-11-30') && r.url().includes('scope=executed'));
    await page.getByRole('button', { name: 'Ver última ruta finalizada', exact: true }).click();
    const report = await (await updated).json();
    expect(report.summary.routes_count).toBeGreaterThanOrEqual(1);
    expect(report.summary.completed_deliveries).toBeGreaterThanOrEqual(2);
    const finishedRoute = report.routes.find((item: { route_id: string }) => item.route_id === route.id);
    expect(finishedRoute.completed_deliveries).toBe(2);
    expect(finishedRoute.distance_km).toBeGreaterThan(0);
    expect(report.summary.distance_km).toBeGreaterThan(0);
    expect(report.summary.emissions_kg_co2).toBeNull();
    expect(report.summary.total_cost_pen).toBeNull();
    await expect(page.getByLabel('Hasta', { exact: true })).toHaveValue('2026-11-30');
    await expect(page.getByRole('row').filter({ hasText: route.code })).toBeVisible();
    await expect(page.getByRole('alert')).toContainText('sin emisiones verificables');
    await expect(page.getByRole('button', { name: 'Configurar costos ambientales', exact: true })).toBeVisible();
    const storedRoute = await (await request.get(`${base}/routes/${route.id}`, { headers })).json();
    await page.getByRole('button', { name: 'Configurar costos ambientales', exact: true }).click();
    const defaulted = page.waitForResponse(r => r.url().endsWith('/sustainability/config/demo-defaults') && r.request().method() === 'POST');
    const calculated = page.waitForResponse(r => r.url().includes('/sustainability/report?') && r.url().includes('end=2026-11-30') && r.url().includes('scope=executed'));
    await page.getByRole('button', { name: 'Usar valores de demostración', exact: true }).click();
    expect((await defaulted).status()).toBe(200);
    const demoReport = await (await calculated).json();
    const demoRoute = demoReport.routes.find((item: { route_id: string }) => item.route_id === route.id);
    expect(demoReport.demonstration_data).toBe(true);
    expect(demoRoute.emissions_kg_co2).toBeGreaterThan(0);
    expect(demoRoute.total_cost_pen).toBeGreaterThan(0);
    await expect(page.getByText(/^Modo demostración: este reporte/)).toBeVisible();
    await expect(page.getByLabel('Precio diesel (PEN/L)', { exact: true })).toHaveValue('5');
    const preservedRoute = await (await request.get(`${base}/routes/${route.id}`, { headers })).json();
    expect(preservedRoute).toEqual(storedRoute);
  } finally {
    expect((await request.put(`${base}/sustainability/config`, { headers, data: originalConfig })).ok()).toBeTruthy();
  }
});

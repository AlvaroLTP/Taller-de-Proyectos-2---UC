import { expect, test } from '@playwright/test';

test('dos entregas consecutivas conservan el progreso más reciente aunque una lectura anterior se demore', async ({ page, request }) => {
  const base = 'http://127.0.0.1:8011/api/v1';
  const session = await request.post('http://127.0.0.1:8011/auth/v1/token', { data: { email: 'admin@e2e.local', password: 'e2e-password' } });
  const headers = { Authorization: `Bearer ${(await session.json()).access_token}` };
  const create = async (resource: string, data: Record<string, unknown>) => {
    const response = await request.post(`${base}/${resource}/`, { headers, data });
    expect(response.status(), await response.text()).toBe(201);
    return response.json();
  };
  const driver = await create('drivers', { name: 'Chofer concurrencia E2E', dni: '55667788', phone: '999111222', license: 'E2E-RACE-LIC', account: { email: 'race-driver@e2e.local', password: 'e2e-password' } });
  const client = await create('clients', { name: 'Cliente concurrencia', phone: '999111222', street: 'Av. Ensayo', district: 'Lima' });
  const vehicle = await create('vehicles', { code: 'E2E-RACE-V', plate: 'RAC-123', type: 'Van', brand: 'Ensayo', model: 'Ensayo', capacity_kg: 1000, capacity_m3: 10, consumption_km_per_l: 10, emissions_per_km: 0.2 });
  const orderData = { client_id: client.id, phone: '999111222', street: 'Av. Ensayo', district: 'Lima', lat: -12.04, lng: -77.03, delivery_date: '2026-01-15', time_window_start: '09:00', time_window_end: '12:00', weight_kg: 10, volume_m3: 1 };
  const first = await create('orders', { ...orderData, code: 'RACE-PEDIDO-1' });
  const second = await create('orders', { ...orderData, code: 'RACE-PEDIDO-2', lng: -77.01 });
  const generated = await request.post(`${base}/routes/generate`, { headers, data: { date: orderData.delivery_date, driver_ids: [driver.id], vehicle_ids: [vehicle.id], order_ids: [first.id, second.id] } });
  const plan = await generated.json();
  expect(plan.valid, JSON.stringify(plan.errors)).toBe(true);
  const routeId = plan.routes[0].id;
  expect((await request.put(`${base}/routes/${routeId}/status`, { headers, data: { status: 'in_route' } })).ok()).toBeTruthy();
  await page.goto('/');
  await page.getByLabel('Email', { exact: true }).fill('race-driver@e2e.local');
  await page.getByLabel('Contraseña', { exact: true }).fill('e2e-password');
  await page.getByRole('button', { name: 'Ingresar', exact: true }).click();
  await expect(page.getByRole('navigation')).toBeVisible();
  await page.goto('/my-deliveries');
  await expect(page.getByText(first.code, { exact: true })).toBeVisible();
  let release!: () => void;
  let started!: () => void;
  const gate = new Promise<void>(resolve => { release = resolve; });
  const firstCaptured = new Promise<void>(resolve => { started = resolve; });
  let reads = 0;
  await page.route('**/api/v1/bootstrap?resources=routes', async intercepted => {
    const index = ++reads;
    const response = await intercepted.fetch();
    if (index === 1) { started(); await gate; }
    await intercepted.fulfill({ response });
  });
  try {
    const cards = page.locator('main .grid > div');
    await cards.filter({ hasText: first.code }).getByRole('button', { name: 'OK', exact: true }).click();
    await firstCaptured;
    await cards.filter({ hasText: second.code }).getByRole('button', { name: 'OK', exact: true }).click();
    await expect.poll(() => reads).toBe(2);
    await page.getByRole('navigation').getByRole('button', { name: 'Mi ruta', exact: true }).click();
    const completed = page.getByText('Completadas', { exact: true }).locator('..').getByText('2', { exact: true });
    await expect(completed).toBeVisible();
    const delayed = page.waitForResponse(r => r.url().endsWith('/bootstrap?resources=routes'));
    release();
    await (await delayed).finished();
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve(true)))));
    await expect(completed).toBeVisible();
  } finally { release(); }
  expect((await request.put(`${base}/routes/${routeId}/status`, { headers, data: { status: 'finished' } })).ok()).toBeTruthy();
});

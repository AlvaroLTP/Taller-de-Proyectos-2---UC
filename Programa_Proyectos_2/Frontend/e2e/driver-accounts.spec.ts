import { expect, test, type Page } from '@playwright/test';

const api = 'http://127.0.0.1:8011/api/v1';
const fixturePassword = 'Clave exclusiva E2E 123!';

async function login(page: Page, email: string, password: string) {
  await page.goto('/');
  await page.getByLabel('Email', { exact: true }).fill(email);
  await page.getByLabel('Contraseña', { exact: true }).fill(password);
  await page.getByRole('button', { name: 'Ingresar', exact: true }).click();
  await expect(page.getByRole('navigation')).toBeVisible();
}

async function credentials(page: Page, email: string) {
  const dialog = page.getByRole('dialog');
  await dialog.getByLabel('Correo de acceso *', { exact: true }).fill(email);
  await dialog.getByLabel('Contraseña de acceso *', { exact: true }).fill(fixturePassword);
  await dialog.getByLabel('Confirmar contraseña *', { exact: true }).fill(fixturePassword);
}

test('administrador crea conductor con cuenta y el chofer ingresa con sus propias entregas', async ({ page, request, browser }) => {
  await login(page, 'admin@e2e.local', 'e2e-password');
  await page.goto('/drivers');
  await page.getByRole('button', { name: 'Nuevo conductor', exact: true }).click();
  const dialog = page.getByRole('dialog');
  await dialog.getByLabel('Nombre completo *', { exact: true }).fill('Chofer con acceso E2E');
  await dialog.getByLabel('DNI *', { exact: true }).fill('98765432');
  await dialog.getByLabel('Teléfono *', { exact: true }).fill('999111222');
  await dialog.getByLabel('Licencia *', { exact: true }).fill('E2E-LOGIN-LIC');
  await expect(dialog.getByRole('checkbox', { name: 'Crear cuenta de acceso del chofer', exact: true })).toBeChecked();
  await credentials(page, 'nuevo-chofer@e2e.local');
  const created = page.waitForResponse(r => r.url().endsWith('/drivers/') && r.request().method() === 'POST');
  await dialog.getByRole('button', { name: 'Registrar conductor', exact: true }).click();
  const response = await created;
  expect(response.status(), await response.text()).toBe(201);
  const driver = await response.json();
  expect(driver.account_user_id).toBeTruthy();
  expect(JSON.stringify(driver)).not.toContain(fixturePassword);
  await expect(page.getByRole('dialog')).toHaveCount(0);
  const row = page.getByRole('row').filter({ hasText: 'Chofer con acceso E2E' });
  await expect(row).toContainText('Cuenta vinculada');
  await expect(row.getByTitle('Crear cuenta de acceso', { exact: true })).toHaveCount(0);
  // Creating another user's login must leave the administrator signed in.
  await expect(page.getByRole('button', { name: 'Nuevo conductor', exact: true })).toBeVisible();
  const session = await request.post('http://127.0.0.1:8011/auth/v1/token', { data: { email: 'admin@e2e.local', password: 'e2e-password' } });
  const headers = { Authorization: `Bearer ${(await session.json()).access_token}` };
  const create = async (resource: string, data: Record<string, unknown>) => {
    const result = await request.post(`${api}/${resource}/`, { headers, data });
    expect(result.status(), await result.text()).toBe(201);
    return result.json();
  };
  const client = await create('clients', { name: 'Cliente acceso E2E', phone: '999111222', street: 'Av. Ensayo', district: 'Lima' });
  const vehicle = await create('vehicles', { code: 'E2E-LOGIN-V', plate: 'LOG-123', type: 'Van', brand: 'Ensayo', model: 'Ensayo', capacity_kg: 1000, capacity_m3: 10, consumption_km_per_l: 10, emissions_per_km: 0.2 });
  const order = await create('orders', { code: 'E2E-LOGIN-PEDIDO', client_id: client.id, phone: '999111222', street: 'Av. Ensayo', district: 'Lima', lat: -12.04, lng: -77.03, delivery_date: '2026-11-29', time_window_start: '09:00', time_window_end: '12:00', weight_kg: 10, volume_m3: 1 });
  const generated = await request.post(`${api}/routes/generate`, { headers, data: { date: order.delivery_date, driver_ids: [driver.id], vehicle_ids: [vehicle.id], order_ids: [order.id] } });
  const result = await generated.json();
  expect(result.valid, JSON.stringify(result.errors)).toBe(true);
  const driverContext = await browser.newContext();
  try {
    const driverPage = await driverContext.newPage();
    await login(driverPage, 'nuevo-chofer@e2e.local', fixturePassword);
    await driverPage.goto('/my-deliveries');
    await expect(driverPage.getByText('E2E-LOGIN-PEDIDO', { exact: true })).toBeVisible();
    await driverPage.goto('/my-route');
    await expect(driverPage.getByText(new RegExp(result.routes[0].code))).toBeVisible();
    await expect(driverPage.getByRole('button', { name: 'Nuevo conductor', exact: true })).toHaveCount(0);
  } finally {
    await driverContext.close();
  }
  expect((await request.post(`${api}/routes/${result.routes[0].id}/cancel`, { headers, data: { reason: 'Fin del ensayo de cuenta de chofer' } })).ok()).toBeTruthy();
});

test('administrador crea acceso para un conductor ya registrado', async ({ page, request, browser }) => {
  const session = await request.post('http://127.0.0.1:8011/auth/v1/token', { data: { email: 'admin@e2e.local', password: 'e2e-password' } });
  const headers = { Authorization: `Bearer ${(await session.json()).access_token}` };
  const response = await request.post(`${api}/drivers/`, { headers, data: { name: 'Conductor previo E2E', dni: '99887766', phone: '999111222', license: 'E2E-PREVIO-LIC' } });
  expect(response.status()).toBe(201);
  const driver = await response.json();
  await login(page, 'admin@e2e.local', 'e2e-password');
  await page.goto('/drivers');
  const row = page.getByRole('row').filter({ hasText: 'Conductor previo E2E' });
  await row.getByTitle('Crear cuenta de acceso', { exact: true }).click();
  await credentials(page, 'chofer-previo@e2e.local');
  const provisioned = page.waitForResponse(r => r.url().endsWith(`/drivers/${driver.id}/account`));
  await page.getByRole('button', { name: 'Crear cuenta de chofer', exact: true }).click();
  const saved = await provisioned;
  expect(saved.status(), await saved.text()).toBe(201);
  await expect(row).toContainText('Cuenta vinculada');
  const driverContext = await browser.newContext();
  try {
    await login(await driverContext.newPage(), 'chofer-previo@e2e.local', fixturePassword);
  } finally { await driverContext.close(); }
});

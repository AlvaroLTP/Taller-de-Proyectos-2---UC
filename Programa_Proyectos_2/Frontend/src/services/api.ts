import { request, ApiError } from './http';
import type { SustainabilityReport, SustainabilityConfig, ReoptimizationOptions, RouteRevision } from '@/types/sprint4';

// Rows retain the SQL field names exposed by the FastAPI contracts.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Row = Record<string, any>;
import type {
  Vehicle,
  Driver,
  DriverCredentials,
  Client,
  Order,
  Route,
  OperationalParameters,
  SustainabilityMetrics,
  ReoptimizationResult,
  DriverSchedule,
  Notification,
} from '@/types';

// ---- Mappers: DB snake_case -> TS camelCase ----

function mapVehicle(r: Row): Vehicle {
  return {
    id: r.id,
    code: r.code,
    plate: r.plate,
    type: r.type,
    brand: r.brand,
    model: r.model,
    capacityKg: +r.capacity_kg,
    capacityM3: +r.capacity_m3,
    consumptionKmPerL: +r.consumption_km_per_l,
    fuelType: r.fuel_type,
    emissionsPerKm: +r.emissions_per_km,
    status: r.status,
    available: r.available,
    driverId: r.driver_id || undefined,
  };
}

function toVehicleRow(v: Partial<Vehicle>): Row {
  return {
    code: v.code,
    plate: v.plate,
    type: v.type,
    brand: v.brand,
    model: v.model,
    capacity_kg: v.capacityKg,
    capacity_m3: v.capacityM3,
    consumption_km_per_l: v.consumptionKmPerL,
    fuel_type: v.fuelType,
    emissions_per_km: v.emissionsPerKm,
    status: v.status,
    available: v.available,
    driver_id: v.driverId,
  };
}

function mapDriver(r: Row): Driver {
  return {
    accountUserId: r.account_user_id || undefined,
    id: r.id,
    name: r.name,
    dni: r.dni,
    phone: r.phone,
    license: r.license,
    licenseType: r.license_type,
    status: r.status,
    available: r.available,
    vehicleId: r.vehicle_id || undefined,
    shiftStart: r.shift_start,
    shiftEnd: r.shift_end,
    avatarInitials: r.avatar_initials,
  };
}

function toDriverRow(d: Partial<Driver>): Row {
  return {
    name: d.name,
    dni: d.dni,
    phone: d.phone,
    license: d.license,
    license_type: d.licenseType,
    status: d.status,
    available: d.available,
    vehicle_id: d.vehicleId,
    shift_start: d.shiftStart,
    shift_end: d.shiftEnd,
    avatar_initials: d.avatarInitials,
  };
}

function mapClient(r: Row): Client {
  return {
    id: r.id,
    name: r.name,
    phone: r.phone,
    email: r.email,
    address: {
      street: r.street,
      reference: r.reference,
      district: r.district,
      neighborhood: r.neighborhood,
      lat: +r.lat,
      lng: +r.lng,
      indications: r.indications,
      accessType: r.access_type,
    },
    priority: r.priority,
    notes: r.notes,
  };
}

function toClientRow(c: Partial<Client>): Row {
  const a = c.address;
  return {
    name: c.name,
    phone: c.phone,
    email: c.email,
    street: a?.street,
    reference: a?.reference,
    district: a?.district,
    neighborhood: a?.neighborhood,
    lat: a?.lat,
    lng: a?.lng,
    indications: a?.indications,
    access_type: a?.accessType,
    priority: c.priority,
    notes: c.notes,
  };
}

function mapOrder(r: Row): Order {
  return {
    id: r.id,
    code: r.code,
    clientId: r.client_id,
    phone: r.phone,
    address: {
      street: r.street,
      reference: r.reference,
      district: r.district,
      neighborhood: r.neighborhood,
      lat: +r.lat,
      lng: +r.lng,
      indications: r.indications,
      accessType: r.access_type,
    },
    deliveryDate: r.delivery_date,
    timeWindowStart: r.time_window_start,
    timeWindowEnd: r.time_window_end,
    priority: r.priority,
    weightKg: +r.weight_kg,
    volumeM3: +r.volume_m3,
    productType: r.product_type,
    observations: r.observations,
    status: r.status,
    preferences: {
      preferredTime: r.preferred_time,
      timeWindowStart: r.pref_time_window_start,
      timeWindowEnd: r.pref_time_window_end,
      priority: r.priority,
      restrictions: r.restrictions || [],
      accessType: r.access_type,
      requiresSpecialAttention: r.requires_special_attention,
      noLunchHours: r.no_lunch_hours,
      requiresPhoneCoordination: r.requires_phone_coordination,
      observations: r.pref_observations,
    },
    routeId: r.route_id || undefined,
    deliveryOrder: r.delivery_order ?? undefined,
    driverId: r.driver_id || undefined,
    deliveredAt: r.delivered_at || undefined,
    incidentReason: r.incident_reason || undefined,
    incidentNotes: r.incident_notes || undefined,
  };
}

function toOrderRow(o: Partial<Order>): Row {
  const a = o.address;
  const p = o.preferences;
  return {
    code: o.code,
    client_id: o.clientId,
    phone: o.phone,
    street: a?.street,
    reference: a?.reference,
    district: a?.district,
    neighborhood: a?.neighborhood,
    lat: a?.lat,
    lng: a?.lng,
    indications: a?.indications,
    access_type: a?.accessType,
    delivery_date: o.deliveryDate,
    time_window_start: o.timeWindowStart,
    time_window_end: o.timeWindowEnd,
    priority: o.priority,
    weight_kg: o.weightKg,
    volume_m3: o.volumeM3,
    product_type: o.productType,
    observations: o.observations,
    status: o.status,
    preferred_time: p?.preferredTime,
    pref_time_window_start: p?.timeWindowStart,
    pref_time_window_end: p?.timeWindowEnd,
    restrictions: p?.restrictions,
    requires_special_attention: p?.requiresSpecialAttention,
    no_lunch_hours: p?.noLunchHours,
    requires_phone_coordination: p?.requiresPhoneCoordination,
    pref_observations: p?.observations,
    route_id: o.routeId || null,
    delivery_order: o.deliveryOrder ?? null,
    driver_id: o.driverId || null,
  };
}

function mapRoute(r: Row): Route {
  const stops = (r.stops || []).map((s: Row) => ({
    orderId: s.orderId || '',
    order: s.order,
    clientName: s.clientName || '',
    address: s.address || '',
    district: s.district || '',
    lat: s.lat || 0,
    lng: s.lng || 0,
    timeWindow: s.timeWindow || '',
    status: s.status,
  }));
  return {
    id: r.id,
    code: r.code,
    driverId: r.driver_id,
    vehicleId: r.vehicle_id,
    date: r.date,
    stops,
    totalDistanceKm: +r.total_distance_km,
    estimatedTimeMin: r.estimated_time_min,
    departureTime: r.departure_time,
    estimatedArrivalTime: r.estimated_arrival_time,
    emissionsKgCO2: +r.emissions_kg_co2,
    status: r.status,
    completedDeliveries: r.completed_deliveries,
    version: r.version,
    requiresReoptimization: r.requires_reoptimization,
    metricsInvalidated: !!r.environmental_basis?.invalidated_by_administrative_change,
    distanceMethod: r.environmental_basis?.method ?? null,
    depot: r.environmental_basis?.depot ? { ...r.environmental_basis.depot, returnToStart: r.environmental_basis.depot.return_to_start } : null,
    totalDeliveries: r.total_deliveries,
  };
}

function mapNotification(r: Row): Notification {
  return {
    id: r.id,
    type: r.type,
    title: r.title,
    message: r.message,
    timestamp: r.created_at,
    read: r.read,
  };
}

function mapParameters(r: Row): OperationalParameters {
  return {
    depot: r.depot ? { ...r.depot, returnToStart: r.depot.return_to_start } : null,
    maxVehicleCapacityKg: +r.max_vehicle_capacity_kg,
    maxWeightKg: +r.max_weight_kg,
    maxVolumeM3: +r.max_volume_m3,
    averageSpeedKmH: +r.average_speed_km_h,
    maxOperationTimeH: +r.max_operation_time_h,
    estimatedConsumptionKmPerL: +r.estimated_consumption_km_per_l,
    emissionFactor: +r.emission_factor,
    fuelType: r.fuel_type,
    maxDistanceKm: +r.max_distance_km,
    maxDeliveriesPerRoute: +r.max_deliveries_per_route,
  };
}

export const appResources = ['vehicles', 'drivers', 'clients', 'orders', 'routes', 'parameters', 'notifications'] as const;
export type AppResource = typeof appResources[number];
export interface AppSnapshot {
  vehicles?: Vehicle[]; drivers?: Driver[]; clients?: Client[]; orders?: Order[];
  routes?: Route[]; parameters?: OperationalParameters; notifications?: Notification[];
}

export const appDataService = {
  async load(resources: readonly AppResource[] = appResources): Promise<AppSnapshot> {
    const selected = [...new Set(resources)].sort().join(',');
    const rows = await request<Row>(`/bootstrap?${new URLSearchParams({ resources: selected })}`);
    const result: AppSnapshot = {};
    if (rows.vehicles) result.vehicles = rows.vehicles.map(mapVehicle).sort((a: Vehicle, b: Vehicle) => a.code.localeCompare(b.code));
    if (rows.drivers) result.drivers = rows.drivers.map(mapDriver).sort((a: Driver, b: Driver) => a.name.localeCompare(b.name));
    if (rows.clients) result.clients = rows.clients.map(mapClient).sort((a: Client, b: Client) => a.name.localeCompare(b.name));
    if (rows.orders) result.orders = rows.orders.map(mapOrder).sort((a: Order, b: Order) => a.code.localeCompare(b.code));
    if (rows.routes) result.routes = rows.routes.map(mapRoute).sort((a: Route, b: Route) => a.code.localeCompare(b.code));
    if (rows.parameters) result.parameters = mapParameters(rows.parameters);
    if (rows.notifications) result.notifications = rows.notifications.map(mapNotification);
    return result;
  },
};

// Operational writes always go through FastAPI, which enforces roles and transactions.
export const vehicleService = {
  async getAll(): Promise<Vehicle[]> {
    return (await request<Row[]>('/vehicles/')).map(mapVehicle).sort((a, b) => a.code.localeCompare(b.code));
  },
  async create(vehicle: Omit<Vehicle, 'id'>): Promise<Vehicle> {
    const row = toVehicleRow(vehicle);
    delete row.driver_id;
    return mapVehicle(await request<Row>('/vehicles/', 'POST', row));
  },
  async update(id: string, updates: Partial<Vehicle>): Promise<Vehicle> {
    const row = toVehicleRow(updates);
    delete row.driver_id;
    return mapVehicle(await request<Row>(`/vehicles/${id}`, 'PATCH', row));
  },
  async toggleAvailability(id: string): Promise<Vehicle> {
    const current = mapVehicle(await request<Row>(`/vehicles/${id}`));
    const available = !current.available;
    const status = available && current.status === 'unavailable' ? 'available'
      : !available && current.status === 'available' ? 'unavailable' : current.status;
    return vehicleService.update(id, { available, status });
  },
  async delete(id: string): Promise<void> { await request(`/vehicles/${id}`, 'DELETE'); },
};

export const driverService = {
  async getAll(): Promise<Driver[]> {
    return (await request<Row[]>('/drivers/')).map(mapDriver).sort((a, b) => a.name.localeCompare(b.name));
  },
  async create(driver: Omit<Driver, 'id'>, account?: DriverCredentials): Promise<Driver> {
    const row = toDriverRow(driver);
    if (account) row.account = account;
    delete row.vehicle_id;
    return mapDriver(await request<Row>('/drivers/', 'POST', row));
  },
  async createAccount(id: string, account: DriverCredentials): Promise<Driver> {
    return mapDriver(await request<Row>(`/drivers/${id}/account`, 'POST', account));
  },
  async update(id: string, updates: Partial<Driver>): Promise<Driver> {
    const row = toDriverRow(updates);
    delete row.vehicle_id;
    return mapDriver(await request<Row>(`/drivers/${id}`, 'PATCH', row));
  },
  async toggleAvailability(id: string): Promise<Driver> {
    const current = mapDriver(await request<Row>(`/drivers/${id}`));
    const available = !current.available;
    return driverService.update(id, { available, status: available ? 'available' : 'resting' });
  },
  async assignVehicle(driverId: string, vehicleId: string): Promise<Driver> {
    return mapDriver(await request<Row>(`/drivers/${driverId}/vehicle`, 'PUT', { vehicle_id: vehicleId }));
  },
  async delete(id: string): Promise<void> { await request(`/drivers/${id}`, 'DELETE'); },
  async getSchedules(): Promise<DriverSchedule[]> {
    return (await driverService.getAll()).map(d => ({
      driverId: d.id, shiftStart: d.shiftStart, shiftEnd: d.shiftEnd,
      status: d.status, available: d.available,
    }));
  },
};

export const clientService = {
  async getAll(): Promise<Client[]> {
    return (await request<Row[]>('/clients/')).map(mapClient).sort((a, b) => a.name.localeCompare(b.name));
  },
  async create(client: Omit<Client, 'id'>): Promise<Client> {
    return mapClient(await request<Row>('/clients/', 'POST', toClientRow(client)));
  },
  async update(id: string, updates: Partial<Client>): Promise<Client> {
    return mapClient(await request<Row>(`/clients/${id}`, 'PATCH', toClientRow(updates)));
  },
  async delete(id: string): Promise<void> { await request(`/clients/${id}`, 'DELETE'); },
};

export const orderService = {
  async getAll(): Promise<Order[]> {
    return (await request<Row[]>('/orders/')).map(mapOrder).sort((a, b) => a.code.localeCompare(b.code));
  },
  async create(order: Omit<Order, 'id'>): Promise<Order> {
    return mapOrder(await request<Row>('/orders/', 'POST', toOrderRow(order)));
  },
  async update(id: string, updates: Partial<Order>, reason?: string): Promise<Order> {
    const row = toOrderRow(updates);
    for (const field of ['status', 'route_id', 'driver_id', 'delivery_order']) delete row[field];
    if (reason) return mapOrder(await request<Row>(`/orders/${id}/administrative`, 'PATCH', { reason, changes: row }));
    return mapOrder(await request<Row>(`/orders/${id}`, 'PATCH', row));
  },
  async updateStatus(id: string, status: Order['status'], extras?: Partial<Order>): Promise<Order> {
    return mapOrder(await request<Row>(`/orders/${id}/status`, 'PUT', {
      status, incident_reason: extras?.incidentReason, incident_notes: extras?.incidentNotes,
    }));
  },
  async delete(id: string, reason?: string): Promise<void> {
    if (reason) await request(`/orders/${id}/administrative`, 'DELETE', { reason });
    else await request(`/orders/${id}`, 'DELETE');
  },
};

export const routeService = {
  async getAll(): Promise<Route[]> { return (await request<Row[]>('/routes/')).map(mapRoute); },
  async getById(id: string): Promise<Route | null> {
    try { return mapRoute(await request<Row>(`/routes/${id}`)); }
    catch (error) { if (error instanceof ApiError && error.status === 404) return null; throw error; }
  },
  async generatePlan(date: string, orderIds: string[], driverIds: string[], vehicleIds: string[]): Promise<Route[]> {
    const result = await request<{ valid: boolean; errors: string[]; routes: Row[] }>('/routes/generate', 'POST', {
      date, order_ids: orderIds, driver_ids: driverIds, vehicle_ids: vehicleIds,
    });
    if (!result.valid) throw new Error(result.errors.join('\n') || 'No se pudo generar el plan');
    return result.routes.map(mapRoute);
  },
  async updateStatus(id: string, status: Route['status']): Promise<Route> {
    return mapRoute(await request<Row>(`/routes/${id}/status`, 'PUT', { status }));
  },
  async cancel(id: string, reason: string): Promise<Route> {
    return mapRoute(await request<Row>(`/routes/${id}/cancel`, 'POST', { reason }));
  },
  async reoptimize(id: string, reason: string, options?: ReoptimizationOptions): Promise<ReoptimizationResult> {
    return request<ReoptimizationResult>(`/routes/${id}/reoptimize`, 'POST', { reason, ...options });
  },
  history: (id: string): Promise<RouteRevision[]> => request(`/routes/${id}/history`),
  async delete(id: string): Promise<void> { await request(`/routes/${id}`, 'DELETE'); },
};

export const parameterService = {
  async get(): Promise<OperationalParameters> { return mapParameters(await request<Row>('/parameters/')); },
  async update(updates: Partial<OperationalParameters>): Promise<OperationalParameters> {
    const row = {
      depot: updates.depot ? { name: updates.depot.name, lat: updates.depot.lat, lng: updates.depot.lng, return_to_start: updates.depot.returnToStart } : updates.depot,
      max_vehicle_capacity_kg: updates.maxVehicleCapacityKg, max_weight_kg: updates.maxWeightKg,
      max_volume_m3: updates.maxVolumeM3, average_speed_km_h: updates.averageSpeedKmH,
      max_operation_time_h: updates.maxOperationTimeH, estimated_consumption_km_per_l: updates.estimatedConsumptionKmPerL,
      emission_factor: updates.emissionFactor, fuel_type: updates.fuelType,
      max_distance_km: updates.maxDistanceKm, max_deliveries_per_route: updates.maxDeliveriesPerRoute,
    };
    return mapParameters(await request<Row>('/parameters/', 'PUT', row));
  },
};

// Environmental business rules run exclusively in FastAPI.
export const sustainabilityService = {
  applyDemoDefaults: (): Promise<SustainabilityConfig> => request('/sustainability/config/demo-defaults', 'POST'),
  getMetrics: (): Promise<SustainabilityMetrics> => request('/sustainability/metrics?scope=all'),
  report: (query: string): Promise<SustainabilityReport> => request(`/sustainability/report?${query}`),
  configuration: (): Promise<SustainabilityConfig> => request('/sustainability/config'),
  configure: (data: SustainabilityConfig): Promise<SustainabilityConfig> => request('/sustainability/config', 'PUT', data),
  export: (query: string): Promise<string> => request(`/sustainability/export?${query}`, 'GET', undefined, 'text'),
};

// ---- Notifications ----
export const notificationService = {
  async getAll(): Promise<Notification[]> {
    return (await request<Row[]>('/notifications/')).map(mapNotification);
  },
  async markAsRead(id: string): Promise<void> { await request(`/notifications/${id}/read`, 'PUT'); },
  async markAllAsRead(): Promise<void> { await request('/notifications/read', 'PUT'); },
};

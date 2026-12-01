import { createContext, useContext, useState, useCallback, useEffect, useMemo, useRef, type ReactNode } from 'react';
import type {
  User,
  Vehicle,
  Driver,
  DriverCredentials,
  Client,
  Order,
  Route,
  OperationalParameters,
  Notification,
  ReoptimizationResult,
  DriverSchedule,
  VehicleSchedule,
} from '@/types';
import * as api from '@/services/api';
import type { ReoptimizationOptions } from '@/types/sprint4';
import { authService } from '@/services/auth';
import { supabase } from '@/services/supabase';
import { clearPendingReads } from '@/services/http';

interface AppContextType {
  currentUser: User | null;
  setCurrentUser: (user: User | null) => void;
  signOut: () => Promise<void>;
  authReady: boolean;

  vehicles: Vehicle[];
  drivers: Driver[];
  clients: Client[];
  orders: Order[];
  routes: Route[];
  parameters: OperationalParameters;
  notifications: Notification[];
  driverSchedules: DriverSchedule[];
  vehicleSchedules: VehicleSchedule[];

  loading: boolean;
  loadError: string | null;
  refreshAll: () => Promise<void>;

  // Vehicle actions
  addVehicle: (v: Omit<Vehicle, 'id'>) => Promise<void>;
  updateVehicle: (id: string, updates: Partial<Vehicle>) => Promise<void>;
  toggleVehicleAvailability: (id: string) => Promise<void>;
  deleteVehicle: (id: string) => Promise<void>;

  // Driver actions
  addDriver: (d: Omit<Driver, 'id'>, account?: DriverCredentials) => Promise<void>;
  createDriverAccount: (id: string, account: DriverCredentials) => Promise<void>;
  updateDriver: (id: string, updates: Partial<Driver>) => Promise<void>;
  toggleDriverAvailability: (id: string) => Promise<void>;
  assignVehicleToDriver: (driverId: string, vehicleId: string) => Promise<void>;
  deleteDriver: (id: string) => Promise<void>;

  // Client actions
  addClient: (c: Omit<Client, 'id'>) => Promise<void>;
  updateClient: (id: string, updates: Partial<Client>) => Promise<void>;
  deleteClient: (id: string) => Promise<void>;

  // Order actions
  addOrder: (o: Omit<Order, 'id'>) => Promise<void>;
  updateOrder: (id: string, updates: Partial<Order>, reason?: string) => Promise<void>;
  updateOrderStatus: (id: string, status: Order['status'], extras?: Partial<Order>) => Promise<void>;
  deleteOrder: (id: string, reason?: string) => Promise<void>;

  // Route actions
  generatePlan: (date: string, orderIds: string[], driverIds: string[], vehicleIds: string[]) => Promise<Route[]>;
  updateRouteStatus: (id: string, status: Route['status']) => Promise<void>;
  cancelRoute: (id: string, reason: string) => Promise<void>;
  reoptimizeRoute: (id: string, reason: string, options?: ReoptimizationOptions) => Promise<ReoptimizationResult>;
  deleteRoute: (id: string) => Promise<void>;

  // Parameters
  updateParameters: (updates: Partial<OperationalParameters>) => Promise<void>;

  // Notifications
  markNotificationRead: (id: string) => Promise<void>;
  markAllNotificationsRead: () => Promise<void>;
}

const AppContext = createContext<AppContextType | null>(null);

function upsert<T extends { id: string }>(items: T[], item: T, label: (value: T) => string): T[] {
  return [...items.filter(value => value.id !== item.id), item].sort((a, b) => label(a).localeCompare(label(b)));
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used within AppProvider');
  return ctx;
}

export function AppProvider({ children }: { children: ReactNode }) {
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [authReady, setAuthReady] = useState(false);
  const [vehicles, setVehicles] = useState<Vehicle[]>([]);
  const [drivers, setDrivers] = useState<Driver[]>([]);
  const [clients, setClients] = useState<Client[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [routes, setRoutes] = useState<Route[]>([]);
  const [parameters, setParameters] = useState<OperationalParameters>({} as OperationalParameters);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const driverSchedules = useMemo(() => drivers.map(d => ({ driverId: d.id, shiftStart: d.shiftStart, shiftEnd: d.shiftEnd, status: d.status, available: d.available })), [drivers]);
  const [vehicleSchedules] = useState<VehicleSchedule[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const signedInUserId = currentUser ? `${currentUser.id}:${currentUser.role}:${currentUser.driverId || ''}` : null;
  const activeUser = useRef<string | null>(null);
  activeUser.current = signedInUserId;
  const requestVersion = useRef(0);
  const resourceVersions = useRef<Record<api.AppResource, number>>({ vehicles: 0, drivers: 0, clients: 0, orders: 0, routes: 0, parameters: 0, notifications: 0 });
  const orderSnapshot = useRef(orders);
  orderSnapshot.current = orders;

  const applySnapshot = useCallback((snapshot: api.AppSnapshot, userId: string | null, versions: Partial<Record<api.AppResource, number>>) => {
    if (activeUser.current !== userId) return;
    if (snapshot.vehicles && versions.vehicles === resourceVersions.current.vehicles) setVehicles(snapshot.vehicles);
    if (snapshot.drivers && versions.drivers === resourceVersions.current.drivers) setDrivers(snapshot.drivers);
    if (snapshot.clients && versions.clients === resourceVersions.current.clients) setClients(snapshot.clients);
    if (snapshot.orders && versions.orders === resourceVersions.current.orders) setOrders(snapshot.orders);
    if (snapshot.routes && versions.routes === resourceVersions.current.routes) setRoutes(snapshot.routes);
    if (snapshot.parameters && versions.parameters === resourceVersions.current.parameters) setParameters(snapshot.parameters);
    if (snapshot.notifications && versions.notifications === resourceVersions.current.notifications) setNotifications(snapshot.notifications);
  }, []);

  const refreshResources = useCallback(async (resources: readonly api.AppResource[]) => {
    const userId = activeUser.current;
    const versions = Object.fromEntries(resources.map(name => [name, ++resourceVersions.current[name]]));
    const snapshot = await api.appDataService.load(resources);
    applySnapshot(snapshot, userId, versions);
  }, [applySnapshot]);

  const mutate = useCallback(async <T,>(resources: readonly api.AppResource[], operation: () => Promise<T>): Promise<T> => {
    const userId = activeUser.current;
    const result = await operation();
    if (activeUser.current !== userId) throw new Error('La sesión cambió; vuelva a consultar sus datos.');
    for (const name of resources) resourceVersions.current[name]++;
    return result;
  }, []);

  const refreshAll = useCallback(async (background = false) => {
    const version = ++requestVersion.current;
    const userId = activeUser.current;
    const isCurrent = () => version === requestVersion.current && userId === activeUser.current;
    if (!background) setLoading(true);
    setLoadError(null);
    try {
      const versions = Object.fromEntries(api.appResources.map(name => [name, ++resourceVersions.current[name]]));
      const snapshot = await api.appDataService.load();
      if (!isCurrent()) return;
      applySnapshot(snapshot, userId, versions);

    } catch (err) {
      if (!isCurrent()) return;
      console.error('Error loading data:', err);
      const msg = err instanceof Error ? err.message : 'Error desconocido';
      setLoadError(`No se pudieron cargar los datos: ${msg}`);
    }
    if (isCurrent()) setLoading(false);
  }, [applySnapshot]);

  // Defer Supabase calls outside its auth callback to avoid holding its session lock.
  useEffect(() => {
    let mounted = true;
    let sequence = 0;
    const restore = async () => {
      const attempt = ++sequence;
      try {
        const user = await authService.getCurrentUser();
        if (mounted && attempt === sequence) setCurrentUser(user);
      } catch {
        if (mounted && attempt === sequence) setCurrentUser(null);
      } finally {
        if (mounted) setAuthReady(true);
      }
    };
    void restore();
    let timer: ReturnType<typeof setTimeout>;
    const { data: sub } = supabase.auth.onAuthStateChange((event) => {
      clearTimeout(timer);
      if (event === 'SIGNED_OUT') {
        sequence++;
        setCurrentUser(null);
        setAuthReady(true);
      } else {
        timer = setTimeout(() => { void restore(); }, 0);
      }
    });
    return () => { mounted = false; clearTimeout(timer); sub.subscription.unsubscribe(); };
  }, []);

  useEffect(() => {
    clearPendingReads();
    if (signedInUserId && authReady) {
      void refreshAll();
    } else {
      requestVersion.current++;
      setVehicles([]); setDrivers([]); setClients([]); setOrders([]); setRoutes([]);
      setNotifications([]);
      setParameters({} as OperationalParameters); setLoadError(null); setLoading(false);
    }
  }, [signedInUserId, authReady, refreshAll]);

  // Vehicle actions
  const addVehicle = useCallback(async (v: Omit<Vehicle, 'id'>) => {
    const saved = await mutate(['vehicles'], () => api.vehicleService.create(v));
    setVehicles(items => upsert(items, saved, item => item.code));
  }, [mutate]);
  const updateVehicle = useCallback(async (id: string, updates: Partial<Vehicle>) => {
    const saved = await mutate(['vehicles', 'routes'], () => api.vehicleService.update(id, updates));
    setVehicles(items => upsert(items, saved, item => item.code));
    await refreshResources(['routes']);
  }, [mutate, refreshResources]);
  const toggleVehicleAvailability = useCallback(async (id: string) => {
    const saved = await mutate(['vehicles', 'routes'], () => api.vehicleService.toggleAvailability(id));
    setVehicles(items => upsert(items, saved, item => item.code));
    await refreshResources(['routes']);
  }, [mutate, refreshResources]);
  const deleteVehicle = useCallback(async (id: string) => {
    await mutate(['vehicles', 'drivers'], () => api.vehicleService.delete(id));
    setVehicles(items => items.filter(item => item.id !== id));
    setDrivers(items => items.map(item => item.vehicleId === id ? { ...item, vehicleId: undefined } : item));
  }, [mutate]);

  // Driver actions
  const addDriver = useCallback(async (d: Omit<Driver, 'id'>, account?: DriverCredentials) => {
    const saved = await mutate(['drivers'], () => api.driverService.create(d, account));
    setDrivers(items => upsert(items, saved, item => item.name));
  }, [mutate]);
  const createDriverAccount = useCallback(async (id: string, account: DriverCredentials) => {
    const saved = await mutate(['drivers'], () => api.driverService.createAccount(id, account));
    setDrivers(items => upsert(items, saved, item => item.name));
  }, [mutate]);
  const updateDriver = useCallback(async (id: string, updates: Partial<Driver>) => {
    const saved = await mutate(['drivers', 'routes'], () => api.driverService.update(id, updates));
    setDrivers(items => upsert(items, { ...saved, accountUserId: saved.accountUserId ?? items.find(item => item.id === id)?.accountUserId }, item => item.name));
    await refreshResources(['routes']);
  }, [mutate, refreshResources]);
  const toggleDriverAvailability = useCallback(async (id: string) => {
    const saved = await mutate(['drivers', 'routes'], () => api.driverService.toggleAvailability(id));
    setDrivers(items => upsert(items, { ...saved, accountUserId: saved.accountUserId ?? items.find(item => item.id === id)?.accountUserId }, item => item.name));
    await refreshResources(['routes']);
  }, [mutate, refreshResources]);
  const assignVehicleToDriver = useCallback(async (driverId: string, vehicleId: string) => {
    await mutate(['drivers', 'vehicles'], () => api.driverService.assignVehicle(driverId, vehicleId));
    await refreshResources(['drivers', 'vehicles']);
  }, [mutate, refreshResources]);
  const deleteDriver = useCallback(async (id: string) => {
    await mutate(['drivers', 'vehicles'], () => api.driverService.delete(id));
    setDrivers(items => items.filter(item => item.id !== id));
    setVehicles(items => items.map(item => item.driverId === id ? { ...item, driverId: undefined } : item));
  }, [mutate]);

  // Client actions
  const addClient = useCallback(async (c: Omit<Client, 'id'>) => {
    const saved = await mutate(['clients'], () => api.clientService.create(c));
    setClients(items => upsert(items, saved, item => item.name));
  }, [mutate]);
  const updateClient = useCallback(async (id: string, updates: Partial<Client>) => {
    const saved = await mutate(['clients'], () => api.clientService.update(id, updates));
    setClients(items => upsert(items, saved, item => item.name));
  }, [mutate]);
  const deleteClient = useCallback(async (id: string) => {
    await mutate(['clients'], () => api.clientService.delete(id));
    setClients(items => items.filter(item => item.id !== id));
  }, [mutate]);

  // Order actions
  const addOrder = useCallback(async (o: Omit<Order, 'id'>) => {
    const saved = await mutate(['orders'], () => api.orderService.create(o));
    setOrders(items => upsert(items, saved, item => item.code));
  }, [mutate]);
  const updateOrder = useCallback(async (id: string, updates: Partial<Order>, reason?: string) => {
    const saved = await mutate(reason ? ['orders', 'routes', 'drivers', 'vehicles'] : ['orders'], () => api.orderService.update(id, updates, reason));
    setOrders(items => upsert(items, saved, item => item.code));
    if (reason) await refreshResources(['orders', 'routes', 'drivers', 'vehicles']);
  }, [mutate, refreshResources]);
  const updateOrderStatus = useCallback(async (id: string, status: Order['status'], extras?: Partial<Order>) => {
    const previousRoute = orderSnapshot.current.find(item => item.id === id)?.routeId;
    const saved = await mutate(['orders', 'routes'], () => api.orderService.updateStatus(id, status, extras));
    setOrders(items => upsert(items, saved, item => item.code));
    const routeId = saved.routeId || previousRoute;
    if (routeId) await refreshResources(['routes']);
  }, [mutate, refreshResources]);
  const deleteOrder = useCallback(async (id: string, reason?: string) => {
    await mutate(reason ? ['orders', 'routes', 'drivers', 'vehicles'] : ['orders'], () => api.orderService.delete(id, reason));
    setOrders(items => items.filter(item => item.id !== id));
    if (reason) await refreshResources(['orders', 'routes', 'drivers', 'vehicles']);
  }, [mutate, refreshResources]);

  // Route actions
  const generatePlan = useCallback(async (date: string, orderIds: string[], driverIds: string[], vehicleIds: string[]) => {
    const newRoutes = await mutate(['orders', 'routes', 'drivers', 'vehicles'], () => api.routeService.generatePlan(date, orderIds, driverIds, vehicleIds));
    await refreshResources(['orders', 'routes', 'drivers', 'vehicles']);
    return newRoutes;
  }, [mutate, refreshResources]);
  const updateRouteStatus = useCallback(async (id: string, status: Route['status']) => {
    const saved = await mutate(status === 'in_route' ? ['routes', 'orders'] : ['routes'], () => api.routeService.updateStatus(id, status));
    setRoutes(items => upsert(items, saved, item => item.code));
    if (status === 'in_route') await refreshResources(['orders']);
  }, [mutate, refreshResources]);
  const cancelRoute = useCallback(async (id: string, reason: string) => {
    await mutate(['orders', 'routes', 'drivers', 'vehicles'], () => api.routeService.cancel(id, reason));
    await refreshResources(['orders', 'routes', 'drivers', 'vehicles']);
  }, [mutate, refreshResources]);
  const reoptimizeRoute = useCallback(async (id: string, reason: string, options?: ReoptimizationOptions) => {
    const result = await mutate(['orders', 'routes', 'drivers', 'vehicles'], () => api.routeService.reoptimize(id, reason, options));
    await refreshResources(['orders', 'routes', 'drivers', 'vehicles']);
    return result;
  }, [mutate, refreshResources]);
  const deleteRoute = useCallback(async (id: string) => {
    await mutate(['orders', 'routes', 'drivers', 'vehicles'], () => api.routeService.delete(id));
    await refreshResources(['orders', 'routes', 'drivers', 'vehicles']);
  }, [mutate, refreshResources]);

  // Parameters
  const updateParameters = useCallback(async (updates: Partial<OperationalParameters>) => {
    const p = await mutate(['parameters'], () => api.parameterService.update(updates));
    setParameters(p);
  }, [mutate]);

  // Notifications
  const markNotificationRead = useCallback(async (id: string) => {
    await mutate(['notifications'], () => api.notificationService.markAsRead(id));
    setNotifications(items => items.map(item => item.id === id ? { ...item, read: true } : item));
  }, [mutate]);
  const markAllNotificationsRead = useCallback(async () => {
    await mutate(['notifications'], () => api.notificationService.markAllAsRead());
    setNotifications(items => items.map(item => ({ ...item, read: true })));
  }, [mutate]);

  const signOut = useCallback(async () => {
    await authService.signOut();
    setCurrentUser(null);
  }, []);

  return (
    <AppContext.Provider
      value={{
        currentUser,
        setCurrentUser,
        signOut,
        authReady,
        vehicles,
        drivers,
        clients,
        orders,
        routes,
        parameters,
        notifications,
        driverSchedules,
        vehicleSchedules,
        loading,
        loadError,
        refreshAll,
        addVehicle,
        updateVehicle,
        toggleVehicleAvailability,
        deleteVehicle,
        addDriver,
        createDriverAccount,
        updateDriver,
        toggleDriverAvailability,
        assignVehicleToDriver,
        deleteDriver,
        addClient,
        updateClient,
        deleteClient,
        addOrder,
        updateOrder,
        updateOrderStatus,
        deleteOrder,
        generatePlan,
        updateRouteStatus,
        cancelRoute,
        reoptimizeRoute,
        deleteRoute,
        updateParameters,
        markNotificationRead,
        markAllNotificationsRead,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

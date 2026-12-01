export type UserRole = 'admin' | 'operator' | 'driver';

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  driverId?: string;
  avatarInitials: string;
}

export type VehicleStatus = 'available' | 'in_route' | 'maintenance' | 'unavailable';
export type FuelType = 'gasoline' | 'diesel' | 'electric' | 'hybrid' | 'cng';

export interface Vehicle {
  id: string;
  code: string;
  plate: string;
  type: string;
  brand: string;
  model: string;
  capacityKg: number;
  capacityM3: number;
  consumptionKmPerL: number;
  fuelType: FuelType;
  emissionsPerKm: number;
  status: VehicleStatus;
  available: boolean;
  driverId?: string;
}

export type DriverStatus = 'available' | 'in_route' | 'unavailable' | 'resting';

export interface Driver {
  id: string;
  name: string;
  dni: string;
  phone: string;
  license: string;
  licenseType: string;
  status: DriverStatus;
  available: boolean;
  vehicleId?: string;
  shiftStart: string;
  shiftEnd: string;
  avatarInitials: string;
  accountUserId?: string;
}

export interface DriverCredentials {
  email: string;
  password: string;
}

export interface Address {
  street: string;
  reference: string;
  district: string;
  neighborhood: string;
  lat: number;
  lng: number;
  indications: string;
  accessType: string;
}

export interface Client {
  id: string;
  name: string;
  phone: string;
  email: string;
  address: Address;
  priority: 'high' | 'medium' | 'low';
  notes: string;
}

export type OrderStatus =
  | 'pending'
  | 'planned'
  | 'in_route'
  | 'delivered'
  | 'not_delivered'
  | 'cancelled';

export interface DeliveryPreferences {
  preferredTime: string;
  timeWindowStart: string;
  timeWindowEnd: string;
  priority: 'high' | 'medium' | 'low';
  restrictions: string[];
  accessType: string;
  requiresSpecialAttention: boolean;
  noLunchHours: boolean;
  requiresPhoneCoordination: boolean;
  observations: string;
}

export interface Order {
  id: string;
  code: string;
  clientId: string;
  phone: string;
  address: Address;
  deliveryDate: string;
  timeWindowStart: string;
  timeWindowEnd: string;
  priority: 'high' | 'medium' | 'low';
  weightKg: number;
  volumeM3: number;
  productType: string;
  observations: string;
  status: OrderStatus;
  preferences: DeliveryPreferences;
  routeId?: string;
  deliveryOrder?: number;
  driverId?: string;
  incidentReason?: string;
  incidentNotes?: string;
  deliveredAt?: string;
}

export type RouteStatus =
  | 'pending'
  | 'preparing'
  | 'in_route'
  | 'finished'
  | 'with_incidents'
  | 'cancelled';

export interface RouteStop {
  orderId: string;
  order: number;
  clientName: string;
  address: string;
  district: string;
  lat: number;
  lng: number;
  timeWindow: string;
  status: OrderStatus;
}

export interface Depot {
  name: string;
  lat: number;
  lng: number;
  returnToStart: boolean;
}

export interface Route {
  id: string;
  code: string;
  driverId: string;
  vehicleId: string;
  date: string;
  stops: RouteStop[];
  totalDistanceKm: number;
  estimatedTimeMin: number;
  departureTime: string;
  estimatedArrivalTime: string;
  emissionsKgCO2: number;
  status: RouteStatus;
  completedDeliveries: number;
  totalDeliveries: number;
  version: number;
  requiresReoptimization: boolean;
  metricsInvalidated: boolean;
  distanceMethod?: string | null;
  depot?: Depot | null;
}

export interface OperationalParameters {
  depot?: Depot | null;
  maxVehicleCapacityKg: number;
  maxWeightKg: number;
  maxVolumeM3: number;
  averageSpeedKmH: number;
  maxOperationTimeH: number;
  estimatedConsumptionKmPerL: number;
  emissionFactor: number;
  fuelType: FuelType;
  maxDistanceKm: number;
  maxDeliveriesPerRoute: number;
}

export interface DriverSchedule {
  driverId: string;
  shiftStart: string;
  shiftEnd: string;
  status: DriverStatus;
  available: boolean;
}

export interface VehicleSchedule {
  vehicleId: string;
  shiftStart: string;
  shiftEnd: string;
  status: VehicleStatus;
  available: boolean;
}

export interface Notification {
  id: string;
  type: 'warning' | 'error' | 'info' | 'success';
  title: string;
  message: string;
  timestamp: string;
  read: boolean;
}

export interface SustainabilityMetrics {
  totalEmissionsKgCO2: number | null;
  totalDistanceKm: number | null;
  estimatedConsumptionL: number | null;
  deliveriesCompleted: number;
  emissionsByRoute: { routeCode: string; emissions: number | null }[];
  emissionsByVehicle: { vehicleCode: string; emissions: number | null }[];
  efficiencyIndex: number | null;
}

export interface CostAnalysis {
  fuelCostTotal: number;
  fuelCostPerRoute: { routeCode: string; cost: number }[];
  fuelCostPerVehicle: { vehicleCode: string; cost: number; fuelType: string }[];
  maintenanceCostTotal: number;
  totalOperationalCost: number;
  costPerDelivery: number;
  costPerKm: number;
  dieselPricePerL: number;
  maintenanceCostPerKm: number;
}

export interface EmissionsBreakdown {
  totalEmissionsKgCO2: number;
  totalEmissionsTonsCO2: number;
  emissionsByFuelType: { fuelType: string; emissions: number; percentage: number }[];
  emissionsByDistrict: { district: string; emissions: number }[];
  emissionsByRoute: { routeCode: string; emissions: number; distance: number }[];
  electricVehicleSavings: number;
  hybridVehicleSavings: number;
  equivalentTreesNeeded: number;
  equivalentCarsOffRoad: number;
}

export interface CarbonCompensationPlan {
  totalEmissionsTonsCO2: number;
  compensationTargetTons: number;
  compensationPercentage: number;
  initiatives: CarbonInitiative[];
  totalCompensationTons: number;
  totalInvestmentUSD: number;
  remainingEmissionsTons: number;
  netEmissionsTons: number;
}

export interface CarbonInitiative {
  id: string;
  name: string;
  description: string;
  type: 'reforestation' | 'renewable_energy' | 'fleet_renewal' | 'route_optimization' | 'carbon_credits';
  compensationTons: number;
  costUSD: number;
  costPerTon: number;
  timeframe: string;
  impact: 'high' | 'medium' | 'low';
}

export interface ReoptimizationResult {
  routeId: string;
  routeCode: string;
  previousDistance: number;
  newDistance: number;
  distanceSaved: number;
  previousEmissions: number;
  newEmissions: number;
  emissionsSaved: number;
  stopsReordered: number;
  reason: string;
  timestamp: string;
  version: number;
  generationTimeMs: number;
  addedOrderIds: string[];
  removedOrderIds: string[];
}

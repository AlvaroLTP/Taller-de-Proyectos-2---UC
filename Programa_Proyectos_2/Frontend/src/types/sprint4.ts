import type { Order, Route } from './index';

export interface ReoptimizationOptions {
  expected_version?: number;
  driver_id?: string;
  vehicle_id?: string;
  add_order_ids?: string[];
  cancel_order_ids?: string[];
  order_updates?: Record<string, {
    priority?: Order['priority']; weight_kg?: number; volume_m3?: number;
    time_window_start?: string; time_window_end?: string;
    pref_time_window_start?: string; pref_time_window_end?: string;
    lat?: number; lng?: number; street?: string;
  }>;
}

export interface RouteRevision {
  id: string; reason: string; outcome: 'success' | 'failed'; created_at: string; elapsed_ms: number;
  actor_id: string;
  before: { route: { version: number; stops: Route['stops']; total_distance_km: number } };
  after: { route: { version: number; stops: Route['stops']; total_distance_km: number } } | null;
  result: { detail?: string };
}

export interface DocumentedValue { value: number; source: string }
export interface OffsetOption {
  name: string; unit: 'credit' | 'tree'; kg_co2_per_unit: number; source: string; horizon: string;
  price_pen_per_unit: number | null; price_source: string | null;
}
export interface SustainabilityConfig {
  use_demo_defaults?: boolean;
  fuel_prices_pen_per_l: Partial<Record<'diesel' | 'gasoline' | 'hybrid', DocumentedValue>>;
  maintenance_pen_per_km: DocumentedValue | null;
  additional_pen_per_route: DocumentedValue | null;
  route_emission_limit_kg: DocumentedValue | null;
  emission_sources: Record<string, string>;
  compensation_target_pct: number | null;
  offset_options: OffsetOption[];
}
export interface EnvironmentalSummary {
  routes_count: number; distance_km: number | null; emissions_kg_co2: number | null;
  known_emissions_subtotal_kg: number; routes_without_emissions: number;
  estimated_consumption_l: number | null; fuel_cost_pen: number | null;
  maintenance_cost_pen: number | null; total_cost_pen: number | null;
  completed_deliveries: number; compliance_pct: number | null; assessed_routes: number;
}
export interface EnvironmentalRoute {
  route_id: string; route_code: string; version: number; date: string; status: string;
  vehicle_id: string; vehicle_code: string; fuel_type: string; distance_km: number | null;
  emissions_kg_co2: number | null; estimated_consumption_l: number | null; completed_deliveries: number;
  fuel_cost_pen: number | null; maintenance_cost_pen: number | null; total_cost_pen: number | null;
  additional_cost_pen: number | null; compliant: boolean | null; emission_limit_kg: number | null;
  missing_parameters: string[]; requires_reoptimization: boolean;
  basis: { factor?: number; factor_source?: string; limitations?: string; method?: string };
}
export interface SustainabilityReport {
  demonstration_data?: boolean;
  period: { start: string; end: string; scope: string };
  previous_period: { start: string; end: string };
  summary: EnvironmentalSummary; previous_summary: EnvironmentalSummary;
  comparison: { emissions_change_kg: number | null; cost_change_pen: number | null };
  routes: EnvironmentalRoute[];
  vehicles: (EnvironmentalSummary & { id: string; label: string })[];
  fuels: (EnvironmentalSummary & { id: string; label: string })[];
  compensation: {
    status: 'proposal_not_executed'; target_pct: number | null; target_kg_co2: number | null;
    alternatives: (OffsetOption & { quantity: number; proposed_kg_co2: number; estimated_cost_pen: number | null })[];
    route_versions: { id: string; version: number }[]; note: string;
  };
  methodology: string; configuration: SustainabilityConfig;
}

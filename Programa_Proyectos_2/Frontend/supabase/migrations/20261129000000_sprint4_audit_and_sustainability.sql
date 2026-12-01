-- Additive Sprint 4 schema only. Review/apply in development before deployment.
-- Do NOT execute the historical simulated-routes seed on operational data.
BEGIN;

ALTER TABLE public.routes ADD COLUMN IF NOT EXISTS version integer NOT NULL DEFAULT 1 CHECK (version >= 1);
ALTER TABLE public.routes ADD COLUMN IF NOT EXISTS requires_reoptimization boolean NOT NULL DEFAULT false;
-- NULL means historical distance/emissions have no verified methodology. Never backfill from a guess.
ALTER TABLE public.routes ADD COLUMN IF NOT EXISTS environmental_basis jsonb;

-- Preserve API UUID strings while enforcing the previously missing relation.
-- Preflight invalid/nonexistent UUIDs first; this conversion may lock/rewrite orders.
-- It deliberately fails on invalid text instead of discarding historical data.
ALTER TABLE public.orders ALTER COLUMN route_id TYPE uuid USING route_id::uuid;
ALTER TABLE public.orders ADD CONSTRAINT orders_route_fkey
  FOREIGN KEY (route_id) REFERENCES public.routes(id) ON DELETE RESTRICT NOT VALID;

CREATE TABLE IF NOT EXISTS public.sustainability_settings (
  id integer PRIMARY KEY CHECK (id = 1),
  data jsonb NOT NULL
);
CREATE TABLE IF NOT EXISTS public.route_revisions (
  id uuid PRIMARY KEY,
  route_id uuid REFERENCES public.routes(id) ON DELETE SET NULL,
  route_code text NOT NULL,
  actor_id uuid NOT NULL,
  reason text NOT NULL,
  outcome text NOT NULL CHECK (outcome IN ('success', 'failed')),
  elapsed_ms integer NOT NULL CHECK (elapsed_ms >= 0),
  before jsonb NOT NULL,
  after jsonb,
  request jsonb NOT NULL,
  result jsonb NOT NULL,
  created_at timestamptz DEFAULT now()
);
CREATE INDEX IF NOT EXISTS route_revisions_route_id_idx ON public.route_revisions(route_id, created_at);
CREATE INDEX IF NOT EXISTS routes_date_status_idx ON public.routes(date, status);
CREATE INDEX IF NOT EXISTS orders_route_status_idx ON public.orders(route_id, status);

ALTER TABLE public.sustainability_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.route_revisions ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.sustainability_settings, public.route_revisions FROM anon, authenticated;
-- Same server SQL role as existing operational tables; never grant client REST writes.
-- No business functions, triggers, prices, factors, targets or simulated records.
COMMIT;

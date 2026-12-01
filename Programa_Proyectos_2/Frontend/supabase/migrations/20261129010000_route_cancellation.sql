-- Allow explicit cancellation without removing historical routes or orders.
BEGIN;
ALTER TABLE public.routes DROP CONSTRAINT IF EXISTS route_status;
ALTER TABLE public.routes ADD CONSTRAINT route_status
  CHECK (status IN ('pending','preparing','in_route','finished','with_incidents','cancelled')) NOT VALID;
ALTER TABLE public.routes VALIDATE CONSTRAINT route_status;
COMMIT;

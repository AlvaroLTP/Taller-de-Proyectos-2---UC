-- Optional real departure point. Existing routes retain their versioned origin snapshots.
BEGIN;
ALTER TABLE public.parameters ADD COLUMN IF NOT EXISTS depot jsonb;
COMMIT;

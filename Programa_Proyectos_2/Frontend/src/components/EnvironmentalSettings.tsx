import { useEffect, useState } from 'react';
import type { Vehicle } from '@/types';
import type { DocumentedValue, SustainabilityConfig } from '@/types/sprint4';
import { sustainabilityService } from '@/services/api';
import { Card, CardHeader } from '@/components/ui/Charts';
import { Button } from '@/components/ui/Button';

export function EnvironmentalSettings({ vehicles, onSaved }: { vehicles: Vehicle[]; onSaved: () => void }) {
  const [data, setData] = useState<SustainabilityConfig | null>(null);
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => { let current = true; void sustainabilityService.configuration().then(c => { if (current) setData(c); }).catch(e => { if (current) setMessage(e.message); }); return () => { current = false; }; }, []);
  if (!data) return <p role="status">{message || 'Cargando parámetros ambientales...'}</p>;
  const set = (update: Partial<SustainabilityConfig>) => setData({ ...data, ...update });
  return <Card><CardHeader title="Parámetros ambientales documentados" subtitle="Use fuentes y tarifas aprobadas por el equipo. Un campo vacío indica información ausente." />
    <form className="space-y-5 p-5" onSubmit={async e => {
      e.preventDefault(); setBusy(true); setMessage('');
      try { setData(await sustainabilityService.configure(data)); setMessage('Parámetros guardados. Documente el factor antes de planificar o reoptimizar.'); onSaved(); }
      catch (error) { setMessage(error instanceof Error ? error.message : 'Error al guardar'); }
      finally { setBusy(false); }
    }}>
      <div className="space-y-3 rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
        <p>Los valores de demostración completan los campos faltantes con datos ilustrativos. Los importes configurados se conservan.</p>
        <Button type="button" variant="outline" disabled={busy} onClick={async () => {
          setBusy(true); setMessage('');
          try { setData(await sustainabilityService.applyDemoDefaults()); setMessage('Valores de demostración guardados'); onSaved(); }
          catch (error) { setMessage(error instanceof Error ? error.message : 'No se pudieron guardar los valores'); }
          finally { setBusy(false); }
        }}>Usar valores de demostración</Button>
        <label className="flex items-center gap-2"><input type="checkbox" checked={data.use_demo_defaults ?? false} onChange={e => set({ use_demo_defaults: e.target.checked })} />Permitir cálculo de demostración con el factor guardado en rutas sin fuente documental</label>
      </div>
      <fieldset className="space-y-3"><legend className="font-semibold">Fuentes de factores de emisión por vehículo</legend>
        <p className="text-sm text-slate-600">El factor kg CO₂/km se configura en Vehículos. La fuente se conserva al generar una nueva versión; no modifica informes históricos.</p>
        {vehicles.map(v => <label key={v.id} className="block text-sm">{v.code} · {v.fuelType} · {v.emissionsPerKm} kg CO₂/km<input aria-label={`Fuente de emisión ${v.code}`} value={data.emission_sources[v.id] || ''} onChange={e => { const sources = { ...data.emission_sources }; if (e.target.value) sources[v.id] = e.target.value; else delete sources[v.id]; set({ emission_sources: sources }); }} className="mt-1 block w-full rounded border p-2" placeholder="Documento, metodología, fecha y alcance del factor" /></label>)}
      </fieldset>
      <fieldset className="space-y-3"><legend className="font-semibold">Tarifas y umbrales</legend>
        {(['diesel', 'gasoline', 'hybrid'] as const).map(fuel => <DocumentedInput key={fuel} label={`Precio ${fuel} (PEN/L)`} value={data.fuel_prices_pen_per_l[fuel] || null} onChange={value => { const prices = { ...data.fuel_prices_pen_per_l }; if (value) prices[fuel] = value; else delete prices[fuel]; set({ fuel_prices_pen_per_l: prices }); }} />)}
        <DocumentedInput label="Mantenimiento (PEN/km)" value={data.maintenance_pen_per_km} onChange={value => set({ maintenance_pen_per_km: value })} />
        <DocumentedInput label="Cargo adicional (PEN/ruta)" value={data.additional_pen_per_route} onChange={value => set({ additional_pen_per_route: value })} />
        <DocumentedInput label="Umbral de emisiones (kg CO₂/ruta)" value={data.route_emission_limit_kg} onChange={value => set({ route_emission_limit_kg: value })} />
      </fieldset>
      <label className="block text-sm">Objetivo de compensación (%)<input aria-label="Objetivo de compensación (%)" type="number" min="0" max="100" step="any" value={data.compensation_target_pct ?? ''} onChange={e => set({ compensation_target_pct: e.target.value === '' ? null : Number(e.target.value) })} className="ml-3 rounded border p-2" /></label>
      <fieldset className="space-y-4"><legend className="font-semibold">Alternativas de compensación</legend>
        {data.offset_options.map((option, i) => <div key={i} className="grid gap-3 rounded-lg border p-4 sm:grid-cols-2">
          {([{ key: 'name', label: 'Nombre', type: 'text' }, { key: 'kg_co2_per_unit', label: 'kg CO₂ por unidad', type: 'number' }, { key: 'source', label: 'Fuente del factor', type: 'text' }, { key: 'horizon', label: 'Horizonte de absorción o vigencia', type: 'text' }, { key: 'price_pen_per_unit', label: 'Precio PEN por unidad (opcional)', type: 'number' }, { key: 'price_source', label: 'Fuente del precio', type: 'text' }] as const).map(field => <label key={field.key} className="text-sm">{field.label}<input aria-label={`${field.label} alternativa ${i + 1}`} type={field.type} min={field.key === 'kg_co2_per_unit' ? '0.000001' : '0'} step="any" required={!field.key.startsWith('price')} value={option[field.key] ?? ''} onChange={e => set({ offset_options: data.offset_options.map((item, n) => n !== i ? item : { ...item, [field.key]: field.type === 'number' ? (e.target.value === '' ? null : Number(e.target.value)) : e.target.value }) })} className="mt-1 block w-full rounded border p-2" /></label>)}
          <label className="text-sm">Unidad<select aria-label={`Unidad alternativa ${i + 1}`} value={option.unit} onChange={e => set({ offset_options: data.offset_options.map((item, n) => n !== i ? item : { ...item, unit: e.target.value as 'tree' | 'credit' }) })} className="ml-3 rounded border p-2"><option value="credit">Crédito</option><option value="tree">Árbol</option></select></label>
          <Button type="button" variant="outline" onClick={() => set({ offset_options: data.offset_options.filter((_, n) => n !== i) })}>Quitar alternativa {i + 1}</Button>
        </div>)}
        <Button type="button" variant="outline" disabled={data.offset_options.length >= 20} onClick={() => set({ offset_options: [...data.offset_options, { name: '', unit: 'credit', kg_co2_per_unit: 0, source: '', horizon: '', price_pen_per_unit: null, price_source: null }] })}>Agregar alternativa</Button>
      </fieldset>
      <Button type="submit" disabled={busy}>{busy ? 'Guardando...' : 'Guardar parámetros ambientales'}</Button>
      {message && <p role="status" className="text-sm">{message}</p>}
    </form>
  </Card>;
}

function DocumentedInput({ label, value, onChange }: { label: string; value: DocumentedValue | null; onChange: (v: DocumentedValue | null) => void }) {
  return <div className="grid gap-3 sm:grid-cols-2"><label className="text-sm">{label}<input aria-label={label} type="number" min="0" step="any" value={value?.value ?? ''} onChange={e => onChange(e.target.value === '' ? null : { value: Number(e.target.value), source: value?.source || '' })} className="mt-1 block w-full rounded border p-2" /></label><label className="text-sm">Fuente de {label}<input aria-label={`Fuente de ${label}`} required={value !== null} disabled={value === null} value={value?.source || ''} onChange={e => onChange({ value: value?.value ?? 0, source: e.target.value })} className="mt-1 block w-full rounded border p-2 disabled:bg-slate-100" /></label></div>;
}

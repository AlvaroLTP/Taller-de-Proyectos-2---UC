import type { Driver, Order, Route, Vehicle } from '@/types';
import type { ReoptimizationOptions } from '@/types/sprint4';

export function ReoptimizationEditor({ route, orders, drivers, vehicles, value, onChange }: {
  route: Route; orders: Order[]; drivers: Driver[]; vehicles: Vehicle[];
  value: ReoptimizationOptions; onChange: (value: ReoptimizationOptions) => void;
}) {
  const assigned = orders.filter(o => o.routeId === route.id && o.status === 'planned');
  const candidates = orders.filter(o => o.status === 'pending' && !o.routeId && o.deliveryDate === route.date);
  const set = (update: Partial<ReoptimizationOptions>) => onChange({ ...value, ...update });
  return <div className="space-y-4 text-sm">
    <label className="block">Conductor<select aria-label="Conductor de reoptimización" value={value.driver_id || route.driverId} onChange={e => set({ driver_id: e.target.value })} className="mt-1 block w-full rounded border p-2">{drivers.map(d => <option key={d.id} value={d.id}>{d.name}{!d.available || d.status !== 'available' ? ' (no disponible)' : ''}</option>)}</select></label>
    <label className="block">Vehículo<select aria-label="Vehículo de reoptimización" value={value.vehicle_id || route.vehicleId} onChange={e => set({ vehicle_id: e.target.value })} className="mt-1 block w-full rounded border p-2">{vehicles.map(v => <option key={v.id} value={v.id}>{v.code} · {v.capacityKg} kg{!v.available || v.status !== 'available' ? ' (no disponible)' : ''}</option>)}</select></label>
    <fieldset className="space-y-2"><legend className="font-medium">Incorporar nuevos pedidos de {route.date}</legend>{candidates.length === 0 && <p>Sin pedidos pendientes para incorporar.</p>}{candidates.map(o => <label key={o.id} className="block"><input type="checkbox" checked={value.add_order_ids?.includes(o.id) || false} onChange={e => set({ add_order_ids: e.target.checked ? [...(value.add_order_ids || []), o.id] : value.add_order_ids?.filter(id => id !== o.id) })} /> Incorporar {o.code}</label>)}</fieldset>
    <fieldset className="space-y-3"><legend className="font-medium">Cambios de pedidos asignados</legend>{assigned.map(o => {
      const updates = value.order_updates?.[o.id] || {};
      const cancelled = value.cancel_order_ids?.includes(o.id) || false;
      const change = (fields: NonNullable<ReoptimizationOptions['order_updates']>[string]) => set({ order_updates: { ...value.order_updates, [o.id]: { ...updates, ...fields } } });
      return <details key={o.id} className="rounded border p-3"><summary>{o.code} · {o.priority} · {o.weightKg} kg</summary><div className="mt-3 space-y-3">
        <label className="block"><input aria-label={`Cancelar pedido ${o.code}`} type="checkbox" checked={cancelled} onChange={e => {
          const changes = { ...value.order_updates }; if (e.target.checked) delete changes[o.id];
          set({ cancel_order_ids: e.target.checked ? [...(value.cancel_order_ids || []), o.id] : value.cancel_order_ids?.filter(id => id !== o.id), order_updates: changes });
        }} /> Cancelar pedido {o.code}</label>
        <fieldset disabled={cancelled} className="grid gap-3 sm:grid-cols-2">
          <label>Prioridad<select aria-label={`Prioridad ${o.code}`} value={updates.priority ?? o.priority} onChange={e => change({ priority: e.target.value as Order['priority'] })} className="block w-full rounded border p-2"><option value="high">Alta</option><option value="medium">Media</option><option value="low">Baja</option></select></label>
          <label>Peso (kg)<input aria-label={`Peso ${o.code}`} type="number" min="0" step="any" value={updates.weight_kg ?? o.weightKg} onChange={e => change({ weight_kg: Number(e.target.value) })} className="block w-full rounded border p-2" /></label>
          <label>Volumen (m³)<input aria-label={`Volumen ${o.code}`} type="number" min="0" step="any" value={updates.volume_m3 ?? o.volumeM3} onChange={e => change({ volume_m3: Number(e.target.value) })} className="block w-full rounded border p-2" /></label>
          <label>Dirección<input aria-label={`Dirección ${o.code}`} value={updates.street ?? o.address.street} onChange={e => change({ street: e.target.value })} className="block w-full rounded border p-2" /></label>
          <label>Ventana desde<input aria-label={`Ventana desde ${o.code}`} type="time" value={updates.time_window_start ?? o.timeWindowStart} onChange={e => change({ time_window_start: e.target.value })} className="block w-full rounded border p-2" /></label>
          <label>Ventana hasta<input aria-label={`Ventana hasta ${o.code}`} type="time" value={updates.time_window_end ?? o.timeWindowEnd} onChange={e => change({ time_window_end: e.target.value })} className="block w-full rounded border p-2" /></label>
          <label>Preferencia desde<input aria-label={`Preferencia desde ${o.code}`} type="time" value={updates.pref_time_window_start ?? o.preferences.timeWindowStart} onChange={e => change({ pref_time_window_start: e.target.value })} className="block w-full rounded border p-2" /></label>
          <label>Preferencia hasta<input aria-label={`Preferencia hasta ${o.code}`} type="time" value={updates.pref_time_window_end ?? o.preferences.timeWindowEnd} onChange={e => change({ pref_time_window_end: e.target.value })} className="block w-full rounded border p-2" /></label>
          <label>Latitud<input aria-label={`Latitud ${o.code}`} type="number" min="-90" max="90" step="any" value={updates.lat ?? o.address.lat} onChange={e => change({ lat: Number(e.target.value) })} className="block w-full rounded border p-2" /></label>
          <label>Longitud<input aria-label={`Longitud ${o.code}`} type="number" min="-180" max="180" step="any" value={updates.lng ?? o.address.lng} onChange={e => change({ lng: Number(e.target.value) })} className="block w-full rounded border p-2" /></label>
        </fieldset>
      </div></details>;
    })}</fieldset>
    <p className="text-slate-500">Los cambios se guardan juntos si el motor encuentra una solución válida. Las rutas iniciadas requieren gestión operativa manual.</p>
  </div>;
}

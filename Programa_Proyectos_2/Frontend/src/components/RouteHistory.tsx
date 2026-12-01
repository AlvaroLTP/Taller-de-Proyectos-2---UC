import { useEffect, useState } from 'react';
import { routeService } from '@/services/api';
import type { RouteRevision } from '@/types/sprint4';
import { Card, CardHeader } from '@/components/ui/Charts';
import { Button } from '@/components/ui/Button';

export function RouteHistory({ id, version }: { id: string; version: number }) {
  const [rows, setRows] = useState<RouteRevision[]>([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    let current = true; setLoading(true); setError('');
    void routeService.history(id).then(data => { if (current) setRows(data); }).catch(e => { if (current) setError(e.message); }).finally(() => { if (current) setLoading(false); });
    return () => { current = false; };
  }, [id, version, retry]);
  return <Card><CardHeader title="Historial de cambios" subtitle={`Versión actual: ${version}`} /><div className="space-y-3 p-5 text-sm">
    {loading ? <p role="status">Consultando historial...</p> : error ? <div role="alert">{error}<Button onClick={() => setRetry(n => n + 1)}>Reintentar historial</Button></div> : rows.length === 0 ? <p>Sin reoptimizaciones registradas.</p> : rows.map(r => <details key={r.id} className="rounded border p-3"><summary>{new Date(r.created_at).toLocaleString('es-PE', { timeZone: 'America/Lima' })} · {r.outcome === 'success' ? 'Aplicada' : 'Fallida'} · {r.reason}</summary>
      <p>Duración: {r.elapsed_ms} ms · Operador: {r.actor_id}</p>
      <p>Antes (v{r.before.route.version}): {r.before.route.total_distance_km} km · {r.before.route.stops.map(s => `${s.order}. ${s.clientName || s.orderId}`).join(' → ')}</p>
      {r.after ? <p>Después (v{r.after.route.version}): {r.after.route.total_distance_km} km · {r.after.route.stops.map(s => `${s.order}. ${s.clientName || s.orderId}`).join(' → ') || 'Sin paradas activas'}</p> : <p>{r.result.detail} · Se conservó la planificación.</p>}
    </details>)}
  </div></Card>;
}

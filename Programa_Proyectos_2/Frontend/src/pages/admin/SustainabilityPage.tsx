import { useEffect, useState } from 'react';
import { useApp } from '@/store/AppContext';
import { PageHeader, StatCard, Card, CardHeader, BarChart } from '@/components/ui';
import { Button } from '@/components/ui/Button';
import { sustainabilityService } from '@/services/api';
import { EnvironmentalSettings } from '@/components/EnvironmentalSettings';
import type { SustainabilityReport } from '@/types/sprint4';
import { Leaf, Route as RouteIcon, Package, DollarSign, Target } from 'lucide-react';

type Tab = 'Resumen' | 'Costos y cumplimiento' | 'Emisiones CO₂' | 'Compensación de carbono';
const display = (n: number | null, unit = '') => n === null ? 'Sin datos suficientes' : `${n.toLocaleString('es-PE', { maximumFractionDigits: 3 })}${unit}`;

export function SustainabilityPage() {
  const { routes, vehicles } = useApp();
  const today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Lima', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
  const [start, setStart] = useState(`${today.slice(0, 8)}01`);
  const [end, setEnd] = useState(today);
  const [scope, setScope] = useState('executed');
  const [activeTab, setActiveTab] = useState<Tab>('Resumen');
  const [report, setReport] = useState<SustainabilityReport | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [downloadError, setDownloadError] = useState('');
  const [reload, setReload] = useState(0);
  const [settings, setSettings] = useState(false);
  const finalizedRoutes = routes.filter(r => r.status === 'finished' || r.status === 'with_incidents');
  const latestFinalized = [...finalizedRoutes].sort((a, b) => b.date.localeCompare(a.date))[0];
  const openRoutesInPeriod = routes.filter(r => r.date >= start && r.date <= end && r.status === 'in_route');
  const latestOutsidePeriod = latestFinalized && (latestFinalized.date < start || latestFinalized.date > end);
  const showLatestFinalized = () => {
    if (!latestFinalized) return;
    setScope('executed');
    setStart(`${latestFinalized.date.slice(0, 8)}01`);
    setEnd(latestFinalized.date);
  };
  const query = new URLSearchParams({ start, end, scope }).toString();
  useEffect(() => {
    let current = true;
    setReport(null); setError('');
    if (!start || !end || start > end) { setError('Seleccione un periodo válido. La fecha final debe ser posterior o igual a la inicial.'); return; }
    void sustainabilityService.report(query).then(data => { if (current) setReport(data); })
      .catch(err => { if (current) setError(err instanceof Error ? err.message : 'No se pudo consultar el reporte'); });
    return () => { current = false; };
  }, [query, start, end, routes, reload]);
  const download = async () => {
    setBusy(true); setDownloadError('');
    try {
      const csv = await sustainabilityService.export(query);
      const url = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' }));
      const link = document.createElement('a'); link.href = url; link.download = `sostenibilidad-${start}-${end}.csv`; link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch (err) { setDownloadError(err instanceof Error ? err.message : 'No se pudo descargar el reporte'); }
    finally { setBusy(false); }
  };
  return <div className="space-y-6">
    <PageHeader title="Sostenibilidad" subtitle="Reportes ambientales, costos y propuestas de compensación" />
    <form className="flex flex-wrap items-end gap-4 rounded-xl border bg-white p-4" onSubmit={e => { e.preventDefault(); setReload(n => n + 1); }}>
      <label className="text-sm">Desde<input aria-label="Desde" type="date" required value={start} onChange={e => setStart(e.target.value)} className="block rounded border p-2" /></label>
      <label className="text-sm">Hasta<input aria-label="Hasta" type="date" required value={end} onChange={e => setEnd(e.target.value)} className="block rounded border p-2" /></label>
      <label className="text-sm">Rutas<select aria-label="Rutas del reporte" value={scope} onChange={e => setScope(e.target.value)} className="block rounded border p-2"><option value="executed">Finalizadas</option><option value="planned">Sin iniciar</option><option value="all">Todas</option></select></label>
      <Button type="submit" variant="outline">Actualizar reporte</Button>
      <Button type="button" disabled={!report || busy} onClick={() => void download()}>{busy ? 'Descargando...' : 'Descargar CSV'}</Button>
      <Button type="button" variant="outline" onClick={() => setSettings(s => !s)}>Parámetros ambientales</Button>
    </form>
    {downloadError && <p role="alert" className="text-red-700">{downloadError}</p>}
    {settings && <EnvironmentalSettings vehicles={vehicles} onSaved={() => setReload(n => n + 1)} />}
    {error ? <Card><div role="alert" className="space-y-3 p-6 text-red-700"><p>{error}</p><Button onClick={() => setReload(n => n + 1)}>Reintentar reporte</Button></div></Card> : !report ? <p role="status">Consultando reporte ambiental...</p> : <>
      <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-900">{report.methodology}</div>
      {report.demonstration_data && <p role="note" className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">Modo demostración: este reporte utiliza valores ilustrativos y factores registrados sin verificación externa cuando falta su fuente. Los costos, umbrales y propuestas de compensación de prueba no representan tarifas reales ni compensaciones ejecutadas.</p>}
      {report.summary.routes_count === 0 && <div role="status" className="space-y-3 rounded-xl bg-slate-50 p-5 text-sm">
        <p>No hay rutas para el periodo y estado seleccionados.</p>
        <p>El reporte utiliza la fecha de planificación de la ruta. Entregar un pedido no cierra automáticamente su ruta.</p>
        {scope === 'executed' && latestOutsidePeriod && <div className="space-y-2">
          <p>La última ruta finalizada tiene fecha {latestFinalized.date.split('-').reverse().join('/')} y está fuera del periodo seleccionado.</p>
          <Button size="sm" variant="outline" onClick={showLatestFinalized}>Ver última ruta finalizada</Button>
        </div>}
        {scope === 'executed' && openRoutesInPeriod.length > 0 && <div className="space-y-2">
          <p>{openRoutesInPeriod.length} ruta(s) del periodo siguen en curso. Tras registrar todas las entregas, use Finalizar ruta para incluirlas en Finalizadas.</p>
          <Button size="sm" variant="outline" onClick={() => setScope('all')}>Ver también rutas abiertas</Button>
        </div>}
      </div>}
      {report.summary.routes_without_emissions > 0 && <p role="alert" className="rounded-xl bg-amber-50 p-4 text-amber-900">{report.summary.routes_without_emissions} rutas sin emisiones verificables. La distancia y las entregas se muestran cuando están disponibles; el CO₂ requiere una fuente del factor conservada en la versión planificada. Documente los factores antes de planificar o reoptimizar rutas sin iniciar. Las rutas finalizadas conservan sus datos históricos.</p>}
      {report.summary.routes_count > 0 && report.summary.total_cost_pen === null && <div role="note" className="space-y-2 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
        <p>Faltan datos para calcular los costos. Revise el precio del combustible, mantenimiento y cargo por ruta, con sus fuentes, y los datos de consumo en el detalle de cada ruta.</p>
        <Button size="sm" variant="outline" onClick={() => setSettings(true)}>Configurar costos ambientales</Button>
      </div>}
      <div role="tablist" aria-label="Secciones de sostenibilidad" className="flex flex-wrap gap-2">{(['Resumen', 'Costos y cumplimiento', 'Emisiones CO₂', 'Compensación de carbono'] as Tab[]).map(tab => <button key={tab} role="tab" aria-selected={activeTab === tab} onClick={() => setActiveTab(tab)} className={`rounded-lg px-4 py-3 text-sm ${activeTab === tab ? 'bg-emerald-700 text-white' : 'bg-white text-slate-700 border'}`}>{tab}</button>)}</div>
      <div role="tabpanel" aria-label={activeTab} className="space-y-6">
        {activeTab === 'Resumen' && <>
          <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
            <StatCard title="CO₂ estimado" value={report.summary.routes_count === 0 ? 'Sin rutas en el filtro' : display(report.summary.emissions_kg_co2, ' kg')} icon={<Leaf />} color="emerald" />
            <StatCard title="Distancia estimada" value={report.summary.routes_count === 0 ? 'Sin rutas en el filtro' : display(report.summary.distance_km, ' km')} icon={<RouteIcon />} color="blue" />
            <StatCard title="Entregas completadas" value={report.summary.completed_deliveries} icon={<Package />} color="blue" />
            <StatCard title="Rutas del periodo" value={report.summary.routes_count} icon={<RouteIcon />} color="indigo" />
          </div>
          <Card><CardHeader title="Comparación con el periodo anterior" subtitle={`${report.previous_period.start} a ${report.previous_period.end}`} /><div className="space-y-2 p-5 text-sm"><p>Rutas anteriores: {report.previous_summary.routes_count}</p><p>Cambio en emisiones: {display(report.comparison.emissions_change_kg, ' kg CO₂')}</p><p>Cambio en costo total: {display(report.comparison.cost_change_pen, ' PEN')}</p><p className="text-slate-500">Una diferencia negativa indica disminución; requiere datos en ambos periodos.</p></div></Card>
        </>}
        {activeTab === 'Costos y cumplimiento' && <>
          <div className="grid gap-4 sm:grid-cols-3"><StatCard title="Combustible estimado" value={display(report.summary.fuel_cost_pen, ' PEN')} icon={<DollarSign />} color="amber" /><StatCard title="Costo operativo estimado" value={display(report.summary.total_cost_pen, ' PEN')} icon={<DollarSign />} color="blue" /><StatCard title="Cumplimiento ambiental" value={display(report.summary.compliance_pct, '%')} subtitle={`${report.summary.assessed_routes} rutas evaluadas de ${report.summary.routes_count}`} icon={<Target />} color="emerald" /></div>
          <p className="text-sm text-slate-600">Costo = litros estimados × precio documentado + km × mantenimiento + cargo por ruta. Sin parámetros no se publica un total. Electricidad y GNC requieren datos con sus unidades.</p>
        </>}
        {activeTab === 'Emisiones CO₂' && <>
          <Card><CardHeader title="Emisiones estimadas por ruta" subtitle="km × factor del vehículo (kg CO₂/km), conservado en cada versión" /><div className="p-5"><BarChart data={report.routes.filter(r => r.emissions_kg_co2 !== null).map(r => ({ label: r.route_code, value: r.emissions_kg_co2!, color: 'bg-emerald-500' }))} unit=" kg" /></div></Card>
          <Card><CardHeader title="Emisiones por combustible" /><div className="p-5"><BarChart data={report.fuels.filter(f => f.emissions_kg_co2 !== null).map(f => ({ label: f.label, value: f.emissions_kg_co2!, color: 'bg-blue-500' }))} unit=" kg" /></div></Card>
        </>}
        {activeTab === 'Compensación de carbono' && <Card><CardHeader title="Propuesta de compensación — no ejecutada" /><div className="space-y-4 p-5 text-sm">
          <p>Emisiones de origen: {display(report.summary.emissions_kg_co2, ' kg CO₂ estimados')}</p><p>Objetivo: {display(report.compensation.target_pct, '%')} · Cantidad a compensar: {display(report.compensation.target_kg_co2, ' kg CO₂')}</p><p>{report.compensation.note}</p>
          {report.compensation.alternatives.length === 0 && <p className="text-amber-800">Configure objetivo, alternativas y fuentes; el cálculo requiere emisiones documentadas.</p>}
          {report.compensation.alternatives.map((a, i) => <div key={i} className="space-y-1 rounded-lg border p-4"><h3 className="font-semibold">{a.name}</h3><p>{a.quantity} {a.unit === 'tree' ? 'árboles' : 'créditos'} × {a.kg_co2_per_unit} kg CO₂/unidad = {a.proposed_kg_co2} kg CO₂ propuestos</p><p>Horizonte: {a.horizon} · Fuente: {a.source}</p><p>Costo estimado: {display(a.estimated_cost_pen, ' PEN')} · Fuente: {a.price_source || 'Sin precio configurado'}</p></div>)}
          <details><summary>Rutas y versiones de origen</summary>{report.compensation.route_versions.map(r => <p key={r.id}>{r.id} · versión {r.version}</p>)}</details>
        </div></Card>}
        {activeTab !== 'Compensación de carbono' && <>
          <Card><CardHeader title="Detalle por ruta" /><div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead className="bg-slate-50"><tr>{['Ruta / versión', 'Vehículo', 'km est.', 'kg CO₂ est.', 'Combustible PEN', 'Total PEN', 'Cumplimiento'].map(h => <th key={h} className="p-3">{h}</th>)}</tr></thead><tbody>{report.routes.map(r => <tr key={r.route_id} className="border-t"><td className="p-3">{r.route_code} / v{r.version}{r.requires_reoptimization && <p className="text-amber-800">Requiere reoptimización</p>}</td><td className="p-3">{r.vehicle_code}</td><td className="p-3">{display(r.distance_km)}</td><td className="p-3">{display(r.emissions_kg_co2)}</td><td className="p-3">{display(r.fuel_cost_pen)}</td><td className="p-3">{display(r.total_cost_pen)}</td><td className="p-3">{r.compliant === null ? 'Sin evaluar' : r.compliant ? 'Cumple' : 'Supera umbral'}</td></tr>)}</tbody></table></div></Card>
          <Card><CardHeader title="Consolidado por vehículo" /><div className="overflow-x-auto"><table className="w-full text-left text-sm"><thead><tr><th className="p-3">Vehículo</th><th className="p-3">kg CO₂ estimados</th><th className="p-3">Costo total PEN</th></tr></thead><tbody>{report.vehicles.map(v => <tr key={v.id} className="border-t"><td className="p-3">{v.label}</td><td className="p-3">{display(v.emissions_kg_co2)}</td><td className="p-3">{display(v.total_cost_pen)}</td></tr>)}</tbody></table></div></Card>
          <Card><CardHeader title="Trazabilidad y parámetros pendientes" /><div className="space-y-3 p-5 text-sm">{report.routes.map(r => <details key={r.route_id}><summary>{r.route_code} · versión {r.version}</summary><p>Factor: {display(r.basis.factor ?? null, ' kg CO₂/km')} · Fuente: {r.basis.factor_source || 'Sin documentar'}</p><p>{r.basis.limitations}</p>{r.missing_parameters.map(m => <p key={m} className="text-amber-900">{m}</p>)}</details>)}</div></Card>
        </>}
      </div>
    </>}
  </div>;
}

import { useState } from 'react';
import { useApp } from '@/store/AppContext';
import { PageHeader, useToast, Toast } from '@/components/ui';
import { Button } from '@/components/ui/Button';
import { Card, CardHeader } from '@/components/ui/Charts';
import { Input, Select } from '@/components/ui/Form';
import { fuelTypeConfig } from '@/utils/formatters';
import { Save, Sliders, Leaf } from 'lucide-react';
import type { FuelType } from '@/types';

export function ParametersPage() {
  const { parameters, updateParameters } = useApp();
  const { toast, showToast } = useToast();
  const [form, setForm] = useState(parameters);
  const [originEnabled, setOriginEnabled] = useState(!!parameters.depot);
  const [originName, setOriginName] = useState(parameters.depot?.name ?? '');
  const [originLat, setOriginLat] = useState(parameters.depot?.lat.toString() ?? '');
  const [originLng, setOriginLng] = useState(parameters.depot?.lng.toString() ?? '');
  const [returnToStart, setReturnToStart] = useState(parameters.depot?.returnToStart ?? false);

  const handleSubmit = async () => {
    try {
      if (originEnabled && (!originName.trim() || !originLat.trim() || !originLng.trim() || !Number.isFinite(Number(originLat)) || !Number.isFinite(Number(originLng)) || Math.abs(Number(originLat)) > 90 || Math.abs(Number(originLng)) > 180)) {
        showToast('Ingrese el nombre y las coordenadas válidas del punto de inicio', 'error');
        return;
      }
      await updateParameters({ ...form, depot: originEnabled ? { name: originName.trim(), lat: Number(originLat), lng: Number(originLng), returnToStart } : null });
      showToast('Parámetros actualizados correctamente');
    } catch (error) {
      showToast(error instanceof Error ? error.message : 'No se pudo completar la operación', 'error');
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Parámetros operativos"
        subtitle="Configuración de parámetros para la planificación y optimización de rutas"
        actions={<Button icon={<Save size={18} />} onClick={handleSubmit}>Guardar parámetros</Button>}
      />

      <div className="grid gap-6 lg:grid-cols-2">
        <Card className="lg:col-span-2">
          <CardHeader title="Punto de inicio del recorrido" subtitle="Ubicación real del almacén o lugar de salida" />
          <div className="space-y-4 p-5">
            <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={originEnabled} onChange={e => setOriginEnabled(e.target.checked)} />Usar punto de inicio</label>
            {originEnabled && <>
              <div className="grid gap-4 sm:grid-cols-3">
                <Input label="Nombre del punto de inicio" value={originName} onChange={e => setOriginName(e.target.value)} />
                <Input label="Latitud del origen" type="number" step="any" min={-90} max={90} value={originLat} onChange={e => setOriginLat(e.target.value)} />
                <Input label="Longitud del origen" type="number" step="any" min={-180} max={180} value={originLng} onChange={e => setOriginLng(e.target.value)} />
              </div>
              <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={returnToStart} onChange={e => setReturnToStart(e.target.checked)} />Incluir regreso al punto de inicio</label>
            </>}
            <p className="text-sm text-slate-500">Se calculará origen → entregas y, si se activa, regreso. La distancia es una estimación geográfica; no sigue calles ni GPS. Los cambios se aplican al generar o reoptimizar rutas.</p>
          </div>
        </Card>
        <Card>
          <CardHeader title="Capacidad y carga" subtitle="Límites de capacidad de vehículos" />
          <div className="grid grid-cols-2 gap-4 p-5">
            <Input label="Capacidad máxima del vehículo (kg)" type="number" value={form.maxVehicleCapacityKg || ''} onChange={(e) => setForm({ ...form, maxVehicleCapacityKg: +e.target.value })} />
            <Input label="Peso máximo por pedido (kg)" type="number" value={form.maxWeightKg || ''} onChange={(e) => setForm({ ...form, maxWeightKg: +e.target.value })} />
            <Input label="Volumen máximo (m³)" type="number" value={form.maxVolumeM3 || ''} onChange={(e) => setForm({ ...form, maxVolumeM3: +e.target.value })} />
            <Input label="Entregas máximas por ruta" type="number" value={form.maxDeliveriesPerRoute || ''} onChange={(e) => setForm({ ...form, maxDeliveriesPerRoute: +e.target.value })} />
          </div>
        </Card>

        <Card>
          <CardHeader title="Operación y velocidad" subtitle="Parámetros de tiempo y distancia" />
          <div className="grid grid-cols-2 gap-4 p-5">
            <Input label="Velocidad promedio (km/h)" type="number" value={form.averageSpeedKmH || ''} onChange={(e) => setForm({ ...form, averageSpeedKmH: +e.target.value })} />
            <Input label="Tiempo máximo de operación (h)" type="number" value={form.maxOperationTimeH || ''} onChange={(e) => setForm({ ...form, maxOperationTimeH: +e.target.value })} />
            <Input label="Distancia máxima permitida (km)" type="number" value={form.maxDistanceKm || ''} onChange={(e) => setForm({ ...form, maxDistanceKm: +e.target.value })} />
          </div>
        </Card>

        <Card>
          <CardHeader title="Combustible y consumo" subtitle="Parámetros de consumo estimado" />
          <div className="grid grid-cols-2 gap-4 p-5">
            <Input label="Consumo estimado (km/L)" type="number" step="0.1" value={form.estimatedConsumptionKmPerL || ''} onChange={(e) => setForm({ ...form, estimatedConsumptionKmPerL: +e.target.value })} />
            <Select label="Tipo de combustible" value={form.fuelType} onChange={(e) => setForm({ ...form, fuelType: e.target.value as FuelType })}>
              {Object.entries(fuelTypeConfig).map(([v, c]) => <option key={v} value={v}>{c.label}</option>)}
            </Select>
          </div>
        </Card>

        <Card>
          <CardHeader title="Sostenibilidad" subtitle="Parámetros ambientales" />
          <div className="grid grid-cols-2 gap-4 p-5">
            <Input label="Factor de emisión (kg CO₂/L)" type="number" step="0.01" value={form.emissionFactor || ''} onChange={(e) => setForm({ ...form, emissionFactor: +e.target.value })} />
            <div className="flex items-end">
              <div className="rounded-lg bg-emerald-50 px-4 py-3 text-sm text-emerald-700">
                <Leaf size={16} className="mb-1 inline" /> El factor por litro es informativo; la planificación utiliza las emisiones por kilómetro del vehículo.
              </div>
            </div>
          </div>
        </Card>
      </div>

      <div className="rounded-xl border border-teal-200 bg-teal-50 p-4">
        <div className="flex items-start gap-3">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-teal-100 text-teal-600">
            <Sliders size={20} />
          </div>
          <div>
            <p className="text-sm font-medium text-teal-900">Parámetros para el motor de optimización</p>
            <p className="mt-1 text-xs text-teal-700">
              Los cambios se guardan en la API y se aplican a las nuevas planificaciones.
              Las emisiones de cada ruta se estiman usando el factor del vehículo.
            </p>
          </div>
        </div>
      </div>

      <Toast {...toast} />
    </div>
  );
}

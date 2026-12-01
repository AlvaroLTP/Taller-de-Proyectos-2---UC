from app.schemas.sustainability import SustainabilityConfig

DEMO_SOURCE = "DEMOSTRACIÓN: valor predeterminado ilustrativo autorizado; no es una tarifa, medición ni fuente comercial real."
DEMO_FACTOR_SOURCE = "DEMOSTRACIÓN: se utiliza el factor kg CO2/km registrado en la versión de la ruta, sin verificación documental externa."


def contains_demo_values(config):
    sources = [v.source for v in config.fuel_prices_pen_per_l.values()]
    sources.extend(v.source for v in (config.maintenance_pen_per_km, config.additional_pen_per_route, config.route_emission_limit_kg) if v is not None)
    sources.extend(config.emission_sources.values())
    sources.extend(o.source for o in config.offset_options)
    sources.extend(o.price_source or "" for o in config.offset_options)
    return config.use_demo_defaults or any(s.startswith("DEMOSTRACIÓN:") for s in sources)


def with_demo_defaults(config, vehicles):
    """Fill only missing settings; never replace vehicle factors or route snapshots."""
    data = config.model_dump(mode="json")
    data["use_demo_defaults"] = True
    for fuel, value in (("diesel", 5), ("gasoline", 5.5), ("hybrid", 5.5)):
        data["fuel_prices_pen_per_l"].setdefault(fuel, {"value": value, "source": DEMO_SOURCE})
    for field, value in (("maintenance_pen_per_km", 0.25), ("additional_pen_per_route", 2), ("route_emission_limit_kg", 5)):
        if data[field] is None:
            data[field] = {"value": value, "source": DEMO_SOURCE}
    for vehicle in vehicles:
        data["emission_sources"].setdefault(str(vehicle.id), DEMO_FACTOR_SOURCE)
    if data["compensation_target_pct"] is None:
        data["compensation_target_pct"] = 100
    if not data["offset_options"]:
        data["offset_options"] = [{
            "name": "Crédito ilustrativo de demostración",
            "unit": "credit", "kg_co2_per_unit": 1000,
            "source": DEMO_SOURCE, "horizon": "Escenario de demostración; sin contratación ni compensación ejecutada",
            "price_pen_per_unit": 40, "price_source": DEMO_SOURCE,
        }]
    return SustainabilityConfig.model_validate(data)

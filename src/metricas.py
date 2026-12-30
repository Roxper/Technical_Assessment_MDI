from collections import Counter
from src.modelos import FiltrarRegistro, MetricasProduccion


class CalculadoraMetricas:
    """Calcula las métricas de producción a partir de registros limpios."""

    def calcular(self, registros: list[FiltrarRegistro]) -> MetricasProduccion:
        total_registros = len(registros)
        if total_registros == 0:
            return MetricasProduccion(
                total_input_records=0,
                valid_cycle_time_records_all=0,
                valid_cycle_time_records_active=0,
                average_cycle_time=None,
                average_cycle_time_active=None,
                total_defects=0,
                total_defects_clipped=0,
                production_count_by_machine={},
                status_breakdown={},
                records_with_errors=0,
                error_percentage=0.0,
                issues_summary={},
            )

        tiempos_todos = [r.cycle_time for r in registros if r.cycle_time is not None]
        tiempos_activos = [r.cycle_time for r in registros if r.cycle_time is not None and r.cycle_time > 0]

        promedio_todos = round(sum(tiempos_todos) / len(tiempos_todos), 4) if tiempos_todos else None
        promedio_activos = round(sum(tiempos_activos) / len(tiempos_activos), 4) if tiempos_activos else None

        total_defectos = sum(r.defect_count or 0 for r in registros)
        total_defectos_recortados = sum(max(0, r.defect_count or 0) for r in registros)

        conteo_maquinas: Counter[str] = Counter()
        conteo_estados: Counter[str] = Counter()
        conteo_incidencias: Counter[str] = Counter()
        registros_con_error = 0

        for r in registros:
            conteo_maquinas[r.machine_id or "UNKNOWN"] += 1
            conteo_estados[r.production_status or "UNKNOWN"] += 1
            if r.has_error:
                registros_con_error += 1
            for incidencia in r.issues:
                conteo_incidencias[incidencia] += 1

        porcentaje_error = round((registros_con_error / total_registros) * 100, 2)

        return MetricasProduccion(
            total_input_records=total_registros,
            valid_cycle_time_records_all=len(tiempos_todos),
            valid_cycle_time_records_active=len(tiempos_activos),
            average_cycle_time=promedio_todos,
            average_cycle_time_active=promedio_activos,
            total_defects=total_defectos,
            total_defects_clipped=total_defectos_recortados,
            production_count_by_machine=dict(sorted(conteo_maquinas.items())),
            status_breakdown=dict(sorted(conteo_estados.items())),
            records_with_errors=registros_con_error,
            error_percentage=porcentaje_error,
            issues_summary=dict(sorted(conteo_incidencias.items())),
        )
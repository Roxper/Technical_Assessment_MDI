from abc import ABC, abstractmethod
import json
from pathlib import Path
from src.modelos import MetricasProduccion


class ReporteBase(ABC):
    """Contrato base para emitir reportes de métricas."""

    @abstractmethod
    def emitir(self, metricas: MetricasProduccion) -> None:
        """Emite o persiste el reporte."""

class ReporteConsola(ReporteBase):
    def formatear(self, metricas: MetricasProduccion) -> str:
        lineas = [
            "=== PRODUCTION METRICS REPORT ===",
            f"01. Total input records:            {metricas.total_input_records}",
            f"02. Average cycle time (all):       {metricas.average_cycle_time}",
            f"    Average cycle time (active>0):  {metricas.average_cycle_time_active}",
            f"03. Total defects (raw):            {metricas.total_defects}",
            f"    Total defects (clipped >=0):    {metricas.total_defects_clipped}",
            "04. Production count by machine:",
        ]
        for maquina, cantidad in metricas.production_count_by_machine.items():
            lineas.append(f"    - {maquina}: {cantidad}")
        lineas.append(
            f"05. Records with errors:            {metricas.error_percentage}% "
            f"({metricas.records_with_errors}/{metricas.total_input_records})"
        )
        if metricas.status_breakdown:
            lineas.append("Status breakdown:")
            for estado, cantidad in metricas.status_breakdown.items():
                lineas.append(f"    - {estado}: {cantidad}")
        if metricas.issues_summary:
            lineas.append("Data quality / anomaly issues:")
            for incidencia, cantidad in metricas.issues_summary.items():
                lineas.append(f"    - {incidencia}: {cantidad}")
        return "\n".join(lineas)

    def emitir(self, metricas: MetricasProduccion) -> None:
        print(self.formatear(metricas))


class ReporteJSON(ReporteBase):
    def __init__(self, ruta_salida: str | Path) -> None:
        self.ruta_salida = Path(ruta_salida)

    def emitir(self, metricas: MetricasProduccion) -> None:
        self.ruta_salida.parent.mkdir(parents=True, exist_ok=True)
        with self.ruta_salida.open("w", encoding="utf-8") as archivo:
            json.dump(metricas.to_dict(), archivo, indent=2)
        print(f"\nStructured report saved to: {self.ruta_salida}")
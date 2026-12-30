from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class FiltrarRegistro:
    #* Representa un registro operativo ya normalizado y validado.

    timestamp: str | None
    machine_id: str | None
    product_id: str | None
    cycle_time: float | None
    production_status: str | None
    defect_count: int | None
    temperature: float | None
    has_error: bool
    issues: list[str] = field(default_factory=list)


@dataclass
class MetricasProduccion:

    total_input_records: int # 1
    valid_cycle_time_records_all: int
    valid_cycle_time_records_active: int
    average_cycle_time: float | None #2
    average_cycle_time_active: float | None
    total_defects: int #3
    total_defects_clipped: int
    production_count_by_machine: dict[str, int] #4
    status_breakdown: dict[str, int]
    records_with_errors: int
    error_percentage: float #5
    issues_summary: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
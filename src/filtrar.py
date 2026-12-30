import math
from typing import Any
from src.modelos import FiltrarRegistro


class FiltrarDatos:
    """Valida, limpia y anota incidencias de calidad sobre registros crudos."""

    _DATOS_NULOS = {"", "null", "none", "nan", "n/a"}

    def __init__(
        self,
        temperatura_max_valida: float = 120.0,
        contar_rechazados_como_error: bool = False,
    ) -> None:
        self.temperatura_max_valida = temperatura_max_valida
        self.contar_rechazados_como_error = contar_rechazados_como_error

    @classmethod
    def _es_faltante(cls, valor: Any) -> bool:
        if valor is None:
            return True
        if isinstance(valor, str) and valor.strip().lower() in cls._DATOS_NULOS:
            return True
        return False

    @classmethod
    def _parsear_float(cls, valor: Any) -> tuple[float | None, bool]:
        if cls._es_faltante(valor):
            return None, False
        try:
            numero = float(valor)
        except (TypeError, ValueError):
            return None, False
        if math.isnan(numero) or math.isinf(numero):
            return None, False
        return numero, True

    @classmethod
    def _parsear_int(cls, valor: Any) -> tuple[int | None, bool]:
        if cls._es_faltante(valor):
            return None, False
        try:
            if isinstance(valor, bool):
                return None, False
            numero = int(float(valor))
        except (TypeError, ValueError):
            return None, False
        return numero, True

    def limpiar(self, registros_crudos: list[dict[str, Any]]) -> list[FiltrarRegistro]:
        limpios: list[FiltrarRegistro] = []

        for crudo in registros_crudos:
            incidencias: list[str] = []

            marca_tiempo = "UNKNOWN" if self._es_faltante(crudo.get("timestamp")) else str(crudo.get("timestamp")).strip()
            if marca_tiempo == "UNKNOWN":
                incidencias.append("missing_timestamp")

            maquina_cruda = crudo.get("machine_id")
            if self._es_faltante(maquina_cruda):
                id_maquina = "UNKNOWN"
                incidencias.append("missing_machine_id")
            else:
                id_maquina = str(maquina_cruda).strip()

            producto_crudo = crudo.get("product_id")
            id_producto = "UNKNOWN" if self._es_faltante(producto_crudo) else str(producto_crudo).strip()

            estado_crudo = crudo.get("production_status")
            estado = "UNKNOWN" if self._es_faltante(estado_crudo) else str(estado_crudo).strip()

            ciclo_val, ciclo_ok = self._parsear_float(crudo.get("cycle_time"))
            if not ciclo_ok:
                incidencias.append("missing_cycle_time")
                tiempo_ciclo = None
            elif ciclo_val < 0:
                incidencias.append("negative_cycle_time")
                tiempo_ciclo = ciclo_val
            elif ciclo_val == 0 and estado.lower() != "downtime":
                incidencias.append("zero_cycle_time_outside_downtime")
                tiempo_ciclo = ciclo_val
            else:
                tiempo_ciclo = ciclo_val

            defecto_val, defecto_ok = self._parsear_int(crudo.get("defect_count"))
            if not defecto_ok or defecto_val is None:
                incidencias.append("invalid_or_missing_defect_count")
                conteo_defectos = 0
            elif defecto_val < 0:
                incidencias.append("negative_defect_count")
                conteo_defectos = defecto_val
            else:
                conteo_defectos = defecto_val

            temp_val, temp_ok = self._parsear_float(crudo.get("temperature"))
            if not temp_ok:
                incidencias.append("missing_temperature")
                temperatura = None
            elif temp_val > self.temperatura_max_valida or temp_val <= 0:
                incidencias.append("outlier_temperature")
                temperatura = temp_val
            else:
                temperatura = temp_val

            if self.contar_rechazados_como_error and estado.lower() == "rejected":
                incidencias.append("rejected_status")

            limpios.append(
                FiltrarRegistro(
                    timestamp=marca_tiempo,
                    machine_id=id_maquina,
                    product_id=id_producto,
                    cycle_time=tiempo_ciclo,
                    production_status=estado,
                    defect_count=conteo_defectos,
                    temperature=temperatura,
                    has_error=bool(incidencias),
                    issues=incidencias,
                )
            )

        return limpios
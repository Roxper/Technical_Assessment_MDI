from abc import ABC, abstractmethod
import csv
import json
from pathlib import Path
from typing import Any


class CargaBase(ABC):
    #* Carga base de los registros crudos desde archivos.

    def __init__(self, ruta: str | Path) -> None:
        self.ruta = Path(ruta)

    @staticmethod
    def _estandarizar_encabezados(fila: dict[str, Any]) -> dict[str, Any]:
        return {str(k).strip().lower().replace(" ", "_"): v for k, v in fila.items()}

    @abstractmethod
    def _leer_base(self, archivo: Any) -> list[dict[str, Any]]:
        ... #* Lee el contenido específico del formato.

    def cargar(self) -> list[dict[str, Any]]:
        if not self.ruta.exists():
            #* Si el archivo no existe imprime:
            raise FileNotFoundError(f"Input file not found: {self.ruta}")
        with self.ruta.open("r", encoding="utf-8", newline="") as archivo:
            filas = self._leer_base(archivo)
        return [self._estandarizar_encabezados(fila) for fila in filas]


class CargaCSV(CargaBase):
    def _leer_base(self, archivo: Any) -> list[dict[str, Any]]:
        return list(csv.DictReader(archivo))


class CargaJSON(CargaBase):
    def _leer_base(self, archivo: Any) -> list[dict[str, Any]]:
        datos = json.load(archivo)
        if not isinstance(datos, list):
            raise ValueError("JSON root must be a list of operating records.")
        return [item for item in datos if isinstance(item, dict)]


class DefinirCarga:
    #* Selecciona el cargador adecuado según la extensión del archivo.

    @staticmethod
    def create(path: str | Path) -> CargaBase:
        tipo = Path(path).suffix.lower()
        if tipo == ".csv":
            return CargaCSV(path)
        if tipo == ".json":
            return CargaJSON(path)
        raise ValueError(f"Unsupported file format: {tipo}. Use .csv or .json")
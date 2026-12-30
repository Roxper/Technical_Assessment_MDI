Technical Assessment - Manufacturing Data Intelligence

Descripción del problema
- Una linea de producción genera registros de operación. Se requiere desarrollar un programa que procese los registros y reporte las metricas de producción.

Arquitectura de la solución
El proyecto sigue un diseño orientado a objetos (POO) separado por responsabilidades, con nombres internos en español y etiquetas/salidas de reporte en inglés:
- src/modelos.py: Define las estructuras de datos (FiltrarRegistro y MetricasProduccion) y la serialización a diccionario (to_dict()).
- src/cargas.py: Implementa la carga de archivos (CargaBase, CargaCSV, CargaJSON, DefinirCarga), y normaliza los encabezados.
- src/filtrar.py: FiltrarDatos valida tipos, detecta nulos, marca incidencias de calidad (issues y has_error) y aplica reglas de validación con un valor por defecto de temperatura máxima válida de 50 °C (configurable únicamente al instanciar la clase en código, sin interfaz externa) y tratamiento de estatus Rejected.
- src/metricas.py: CalculadoraMetricas calcula total de registros, promedio de tiempo de ciclo (total y activo > 0), defectos (crudos y recortados a >= 0), conteo por máquina, desglose por estatus, resumen de incidencias y porcentaje de error.
- src/reportes.py: Contrato y emisores (ReporteBase, ReporteConsola, ReporteJSON).
- src/app.py: Aplicación web en Flask con carga de archivos (.csv / .json), vista HTML de reporte (/report) y endpoint JSON (/api/report).

Tecnologías utilizadas
- Para el desarrollo se utilizó:
- Python 3 (tipado, dataclasses, abc, pathlib, csv, json, tempfile, collections.Counter).
- Flask para la interfaz web y el endpoint API.
- HTML / JavaScript mínimo embebido en app.py para el formulario de subida y visualización.
- Para el despliegue se utilizó:
- Git/GitHub como repositorio en línea.
- Vercel como host web.

Instrucciones de instalación
- Entrar a Vercel y registrarse.
- Presionar el botón Add New, seguido de Project.
- Importar el repositorio.

Instrucciones de ejecución
- Entrar en el link https://technicalassessment-wine.vercel.app
- Presionar el botón "Load data file"
- Agregar el archivo CSV o JSON
- Elegir si se desea que un registro rechazado por calidad se cuente como error.
- Presionar el botón "Generate Report"

Pruebas realizadas
- Se probó la lectura del archivo "SampleData1.csv"
- Se probó la lectura de un archivo JSON con los mismos datos de "SampleData1.csv"
- Se probó cargar otros tipos de archivos

Limitaciones conocidas
- Sin configuración externa de umbrales: el parámetro "temperatura_max_valida" usa 50 °C por defecto y solo puede modificarse instanciando FiltrarDatos en código, no desde la interfaz web ni mediante variables de entorno.
- En caso de cargar archivos de gran tamaño o con otro formato y presionar el botón "Generate Report", la página mostrará el error 413 FUNCTION_PAYLOAD_TOO_LARGE

Herramientas de IA utilizadas y su uso:
- Se utilizaron las IA's Claude y Gemini
- Se utilizaron principalmente en la resolución de dudas en con respecto a conceptos.
- En la generación de app.py y toda la implementación de FLASK en el proyecto.
- En la generación de reportes.py y de cargas.py.

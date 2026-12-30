from pathlib import Path
import json
import tempfile
from flask import Flask, request, Response

from src.cargas import DefinirCarga
from src.filtrar import FiltrarDatos
from src.metricas import CalculadoraMetricas
from src.reportes import ReporteConsola

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB máx.

TIPOS_PERMITIDOS = {".csv", ".json"}


def render_page(
    error: str | None = None,
    metrics: dict | None = None,
    text_report: str | None = None,
    filename: str | None = None,
    include_rejected: bool = False,
) -> str:
    checked = "checked" if include_rejected else ""
    error_html = f'<p style="color:#b00020;"><strong>Error:</strong> {error}</p>' if error else ""
    selected_label = filename or "No file selected"

    result_html = ""
    if metrics is not None:
        machines_rows = "".join(
            f"<tr><td>{m}</td><td>{c}</td></tr>"
            for m, c in metrics["production_count_by_machine"].items()
        )
        issues_rows = "".join(
            f"<tr><td>{k}</td><td>{v}</td></tr>"
            for k, v in metrics["issues_summary"].items()
        ) or "<tr><td colspan='2'>None</td></tr>"

        result_html = f"""
        <hr>
        <h2>Report for: {filename}</h2>
        <ul>
            <li><strong>01. Total input records:</strong> {metrics["total_input_records"]}</li>
            <li><strong>02. Average cycle time (all):</strong> {metrics["average_cycle_time"]} (active &gt; 0: {metrics["average_cycle_time_active"]})</li>
            <li><strong>03. Total defects:</strong> {metrics["total_defects"]} (clipped &gt;= 0: {metrics["total_defects_clipped"]})</li>
            <li><strong>05. Records with errors:</strong> {metrics["error_percentage"]}% ({metrics["records_with_errors"]}/{metrics["total_input_records"]})</li>
        </ul>

        <h3>04. Production count by machine</h3>
        <table border="1" cellpadding="6" cellspacing="0">
            <tr><th>Machine ID</th><th>Count</th></tr>
            {machines_rows}
        </table>

        <h3>Data quality issues</h3>
        <table border="1" cellpadding="6" cellspacing="0">
            <tr><th>Issue</th><th>Count</th></tr>
            {issues_rows}
        </table>

        <h3>Console format</h3>
        <pre>{text_report}</pre>

        <h3>Structured JSON</h3>
        <pre>{json.dumps(metrics, indent=2)}</pre>
        """

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Technical Assessment</title>
</head>
<body>
  <h1>Technical Assessment</h1>
  <h2>Software Technical Assessment</h2>

  {error_html}

  <form method="post" action="/report" enctype="multipart/form-data">
    <input id="file-input" type="file" name="file" accept=".csv,.json" required style="display:none;">
    <p>
      <button type="button" onclick="document.getElementById('file-input').click()">Load data file</button>
      <span id="file-name">{selected_label}</span>
    </p>
    <p>
      <label>
        <input type="checkbox" name="include_rejected" {checked}>
        Count Rejected status as error
      </label>
    </p>
    <p><button type="submit">Generate Report</button></p>
  </form>

  <script>
    const fileInput = document.getElementById("file-input");
    const fileName = document.getElementById("file-name");
    fileInput.addEventListener("change", () => {{
      fileName.textContent = fileInput.files.length ? fileInput.files[0].name : "No file selected";
    }});
  </script>

  {result_html}
</body>
</html>
"""


@app.get("/")
def inicio():
    return render_page()


@app.post("/report")
def generar_reporte():
    archivo_subido = request.files.get("file")
    if archivo_subido is None or not archivo_subido.filename:
        return render_page(error="Please select a CSV or JSON file."), 400

    extension = Path(archivo_subido.filename).suffix.lower()
    if extension not in TIPOS_PERMITIDOS:
        return render_page(error="Unsupported format. Upload a .csv or .json file."), 400

    incluir_rechazados = request.form.get("include_rejected") == "on"

    ruta_temporal: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as tmp:
            archivo_subido.save(tmp.name)
            ruta_temporal = Path(tmp.name)

        registros_crudos = DefinirCarga.crear(ruta_temporal).cargar()
        filtrador = FiltrarDatos(contar_rechazados_como_error=incluir_rechazados)
        registros_limpios = filtrador.limpiar(registros_crudos)
        metricas = CalculadoraMetricas().calcular(registros_limpios)

        consola = ReporteConsola()
        return render_page(
            metrics=metricas.to_dict(),
            text_report=consola.formatear(metricas),
            filename=Path(archivo_subido.filename).name,
            include_rejected=incluir_rechazados,
        )
    except Exception as exc:
        return render_page(error=str(exc)), 400
    finally:
        if ruta_temporal is not None and ruta_temporal.exists():
            ruta_temporal.unlink(missing_ok=True)


@app.post("/api/report")
def api_report():
    archivo_subido = request.files.get("file")
    if archivo_subido is None or not archivo_subido.filename:
        return Response(json.dumps({"error": "Missing file"}), status=400, mimetype="application/json")

    extension = Path(archivo_subido.filename).suffix.lower()
    if extension not in TIPOS_PERMITIDOS:
        return Response(json.dumps({"error": "Invalid extension"}), status=400, mimetype="application/json")

    ruta_temporal: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as tmp:
            archivo_subido.save(tmp.name)
            ruta_temporal = Path(tmp.name)

        registros_crudos = DefinirCarga.crear(ruta_temporal).cargar()
        registros_limpios = FiltrarDatos().limpiar(registros_crudos)
        metricas = CalculadoraMetricas().calcular(registros_limpios)
        return Response(json.dumps(metricas.to_dict(), indent=2), mimetype="application/json")
    finally:
        if ruta_temporal is not None and ruta_temporal.exists():
            ruta_temporal.unlink(missing_ok=True)


if __name__ == "__main__":
    app.run(port=8000, debug=True)
from flask import Flask

main = Flask(__name__)

PAGINA_ENTRADA = """<!doctype html>
<meta charset="utf-8">
<h1>Technical Assessment</h1>
<h2>Software Technical Assessment</h2>
<p><button>Load data file</button></p>
<p><button>Generate Report</button></p>
"""

@main.get("/")
def inicio():
    return PAGINA_ENTRADA


if __name__ == "__main__":
    main.run(port=8000)
import subprocess

import yaml
from flask import Flask, request

from config import TOKEN_GITHUB

app = Flask(__name__)


@app.route("/informe")
def informe():
    nombre = request.args.get("nombre", "")
    salida = subprocess.check_output("ls -l /informes/" + nombre, shell=True)
    return salida


@app.route("/config", methods=["POST"])
def config():
    datos = yaml.load(request.data)
    return {"claves": list(datos.keys()), "token": TOKEN_GITHUB[:4]}


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True)

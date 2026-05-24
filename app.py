"""PC Checklist App — Backend Flask + API REST."""

import os
import sys
from flask import Flask, request, jsonify, send_from_directory

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from database import init_db, create_equipment, update_equipment, get_equipment, list_equipments, delete_equipment

app = Flask(__name__, static_folder="static", static_url_path="")

CATEGORIES = [
    "Sistema Operativo y Actualizaciones",
    "Software Base",
    "Seguridad",
    "Configuraciones del Sistema",
    "Políticas y Auditoría",
]

DEFAULT_ITEMS = {
    "Sistema Operativo y Actualizaciones": [
        "Versión de SO instalada y actualizada",
        "Últimos parches de seguridad aplicados",
        "Drivers actualizados",
        "Repositorios actualizados (Linux) / Windows Update al día",
    ],
    "Software Base": [
        "Suite ofimática (LibreOffice / Office)",
        "Navegador web (Chrome / Firefox / Edge)",
        "Lector PDF",
        "Compresor de archivos (7-Zip / WinRAR)",
        "Cliente de correo electrónico",
        "Cliente VPN",
        "Software de acceso remoto (AnyDesk / TeamViewer)",
        "Java Runtime (si aplica)",
    ],
    "Seguridad": [
        "Antivirus / EDR instalado y actualizado",
        "Firewall del SO habilitado",
        "Cifrado de disco (BitLocker / LUKS)",
        "Control de cuentas (UAC activado / sudo configurado)",
        "Bloqueo automático de pantalla configurado",
        "Antivirus en tiempo real activo",
    ],
    "Configuraciones del Sistema": [
        "Hostname según nomenclatura establecida",
        "Unido a dominio / grupo de trabajo",
        "Usuarios locales configurados",
        "Particiones y almacenamiento correctos",
        "Red configurada (IP / DNS)",
        "Impresoras configuradas (si aplica)",
        "Acceso a recursos de red verificado",
    ],
    "Políticas y Auditoría": [
        "Política de contraseñas configurada",
        "Registro de eventos / logs habilitado",
        "Políticas de grupo aplicadas (Windows)",
        "Conexiones de escritorio remoto configuradas",
        "Dispositivos de almacenamiento extraíble controlados",
    ],
}


# ─── API ────────────────────────────────────────────────────────

@app.route("/api/categories")
def get_categories():
    return jsonify(DEFAULT_ITEMS)


@app.route("/api/equipments", methods=["GET"])
def api_list_equipments():
    search = request.args.get("q", "")
    equipments = list_equipments(search)
    return jsonify(equipments)


@app.route("/api/equipments/<int:eq_id>", methods=["GET"])
def api_get_equipment(eq_id):
    eq = get_equipment(eq_id)
    if not eq:
        return jsonify({"error": "Equipo no encontrado"}), 404
    return jsonify(eq)


@app.route("/api/equipments", methods=["POST"])
def api_create_equipment():
    data = request.get_json()
    if not data:
        return jsonify({"error": "Datos requeridos"}), 400
    if not data.get("name") or not data.get("serial"):
        return jsonify({"error": "Nombre y serial son obligatorios"}), 400
    try:
        eq = create_equipment(data)
        return jsonify(eq), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/equipments/<int:eq_id>", methods=["PUT"])
def api_update_equipment(eq_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "Datos requeridos"}), 400
    if not data.get("name") or not data.get("serial"):
        return jsonify({"error": "Nombre y serial son obligatorios"}), 400
    try:
        eq = update_equipment(eq_id, data)
        if not eq:
            return jsonify({"error": "Equipo no encontrado"}), 404
        return jsonify(eq)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/equipments/<int:eq_id>", methods=["DELETE"])
def api_delete_equipment(eq_id):
    if delete_equipment(eq_id):
        return jsonify({"message": "Eliminado correctamente"})
    return jsonify({"error": "Equipo no encontrado"}), 404


# ─── STATIC FILES ───────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("static", "index.html")


# ─── MAIN ───────────────────────────────────────────────────────

if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_ENV") == "development"
    app.run(host="0.0.0.0", port=port, debug=debug)

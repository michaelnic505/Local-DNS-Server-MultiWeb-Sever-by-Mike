from flask import Flask, request, send_from_directory
import os

app = Flask(__name__)

# CONFIGURACIÓN DE RUTAS
# Asegúrate de que las rutas sean correctas para tu disco D:
SITIOS = {
    "spider.intranet": "D:/html/SpiderWeb",
    "electrica.intranet": "D:/html/ElectricaWeb",
    "stream.intranet" : "D:/html/experimento_streaming"
}

@app.route('/')
def index():
    # Detectamos el nombre que el usuario escribió en la URL
    host = request.host.lower().split(':')[0]
    
    if host in SITIOS:
        carpeta = SITIOS[host]
        print(f"[*] Sirviendo PORTADA de: {host} desde {carpeta}")
        return send_from_directory(carpeta, 'index.html')
    
    return f"Bienvenido a la red de Mike. El sitio '{host}' no está configurado.", 404

@app.route('/<path:filename>')
def servir_archivos(filename):
    host = request.host.lower().split(':')[0]
    
    if host in SITIOS:
        carpeta = SITIOS[host]
        # Esto permite que carguen imágenes, estilos CSS y otros archivos
        return send_from_directory(carpeta, filename)
    
    return "Archivo no encontrado", 404

if __name__ == "__main__":
    print("--- SERVIDOR WEB MULTI-SITIO DE MIKE ACTIVO ---")
    print(f"Sitios configurados: {list(SITIOS.keys())}")
    # Escuchamos en todas las IPs (0.0.0.0) en el puerto 80
    app.run(host='0.0.0.0', port=80, debug=False)
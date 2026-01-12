import socket
import sys
import signal

# --- CONFIGURACIÓN CENTRALIZADA ---
IP_SERVIDOR = "10.147.17.139" #ZeroTier Network
#IP_SERVIDOR = "192.168.100.10" #Local Network
DNS_PUBLICO = "1.1.1.1"
MIS_DOMINIOS = ["spider.intranet", "electrica.intranet","stream.intranet" ,"intranet"]

# FUNCIÓN DE SALIDA LIMPIA
def salida_limpia(sig, frame):
    print("\n\n[!] Saliendo de la red de Mike... ¡Hasta luego!")
    sys.exit(0)

# REGISTRAMOS LA SEÑAL DE CTRL + C
signal.signal(signal.SIGINT, salida_limpia)

def iniciar_dns():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.bind(('0.0.0.0', 53))
        sock.settimeout(1.0) 
    except Exception as e:
        print(f"ERROR: Puerto 53 ocupado: {e}")
        return

    try:
        SIO_UDP_CONNRESET = 0x9800000C
        sock.ioctl(socket.SIO_UDP_CONNRESET, False)
    except:
        pass 

    print(f"--- DNS SERVER DE MIKE ACTIVO ---")
    print(f"Dominios: {MIS_DOMINIOS}")
    print("Presiona Ctrl + C para detenerlo.")

    while True:
        try:
            data, addr = sock.recvfrom(512)
            raw_data = str(data).lower()
            
            es_mio = any(dominio in raw_data for dominio in MIS_DOMINIOS)

            if es_mio:
                # Extraemos los bytes del dominio (empiezan en el byte 12)
                # Buscamos el final de la sección de la pregunta (byte 00)
                final_nombre = data.find(b"\x00", 12)
                nombre_raw = data[12:final_nombre]
                # Limpieza rápida: quitamos caracteres no imprimibles para verlo mejor
                dominio_legible = "".join([chr(b) if 32 <= b <= 126 else "." for b in nombre_raw])
                print(f"[!] Consulta LOCAL de {addr[0]}")
                print(f"    🔍 Dominio detectado: {dominio_legible}")

                res = data[:2] + b"\x81\x80\x00\x01\x00\x01\x00\x00\x00\x00"
                final_pregunta = data.find(b"\x00", 12) + 5
                res += data[12:final_pregunta]
                res += b"\xc0\x0c\x00\x01\x00\x01\x00\x00\x00\x3c\x00\x04"
                res += socket.inet_aton(IP_SERVIDOR)
                sock.sendto(res, addr)
            else:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as proxy:
                    proxy.sendto(data, (DNS_PUBLICO, 53))
                    try:
                        proxy.settimeout(1)
                        respuesta_internet, _ = proxy.recvfrom(512)
                        sock.sendto(respuesta_internet, addr)
                    except:
                        pass
        
        except socket.timeout:
            continue
        except ConnectionResetError:
            continue
        except Exception:
            continue

if __name__ == "__main__":
    iniciar_dns()
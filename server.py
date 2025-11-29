import socket
import threading
import time
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from datetime import datetime
import random

# === CONFIGURACIÓN ===
HOST = '0.0.0.0'
TCP_PORT = 5000
UDP_PORT = 5001
SWITCH_AFTER_MESSAGES = 15  # Cambiar después de 15 mensajes

# === VARIABLES GLOBALES ===
tcp_message_count = 0
udp_message_count = 0
total_messages = 0

# Datos para graficar
x_data = []
y_data = []
data_lock = threading.Lock()

def process_payload(payload):
    """Convierte el payload a valor numérico para graficar"""
    try:
        # Intentar convertir directamente a número
        return float(payload)
    except ValueError:
        # Si es texto, convertir cada carácter a ASCII y promediar
        if not payload:
            return 0
        ascii_values = [ord(c) for c in payload]
        return sum(ascii_values) / len(ascii_values)

def tcp_server():
    global tcp_message_count, total_messages
    
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, TCP_PORT))
    server.listen(1)
    
    print(f"🔵 Servidor TCP escuchando en puerto {TCP_PORT}")
    
    while True:
        try:
            conn, addr = server.accept()
            print(f"✅ Cliente TCP conectado: {addr}")
            
            # Reiniciar contador para nueva conexión
            tcp_message_count = 0
            
            with conn:
                conn.settimeout(1.0)  # Timeout para no bloquear
                
                while True:
                    try:
                        data = conn.recv(1024)
                        if not data:
                            break
                            
                        payload = data.decode('utf-8', errors='ignore').strip()
                        
                        # Procesar y guardar datos
                        numeric_value = process_payload(payload)
                        
                        with data_lock:
                            total_messages += 1
                            tcp_message_count += 1
                            x_data.append(total_messages)
                            y_data.append(numeric_value)
                        
                        print(f"📥 [TCP] De {addr} | Mensajes: {tcp_message_count}/{SWITCH_AFTER_MESSAGES} | Bytes: {len(payload)}")
                        print(f"   Payload: {payload[:50]}{'...' if len(payload) > 50 else ''}")
                        print(f"   Valor numérico: {numeric_value:.2f}")
                        
                        # Verificar si es momento de cambiar a UDP
                        if tcp_message_count >= SWITCH_AFTER_MESSAGES:
                            print("🔄🔄🔄 ENVIANDO SWITCH_TO_UDP 🔄🔄🔄")
                            try:
                                conn.sendall(b"SWITCH_TO_UDP\n")
                                print("✅ Orden SWITCH_TO_UDP enviada")
                            except:
                                print("❌ Error enviando SWITCH_TO_UDP")
                            break
                            
                    except socket.timeout:
                        continue
                    except Exception as e:
                        print(f"❌ Error en TCP: {e}")
                        break
                        
            print(f"🔴 Cliente TCP desconectado: {addr}")
            
        except Exception as e:
            print(f"❌ Error aceptando conexión TCP: {e}")

def udp_server():
    global udp_message_count, total_messages
    
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind((HOST, UDP_PORT))
    server.settimeout(1.0)
    
    print(f"🟠 Servidor UDP escuchando en puerto {UDP_PORT}")
    
    client_address = None
    
    while True:
        try:
            data, addr = server.recvfrom(2048)
            
            if client_address is None or client_address != addr:
                client_address = addr
                udp_message_count = 0  # ✅ Reiniciar para cliente nuevo
                print(f"✅ Cliente UDP identificado: {addr}")
            
            payload = data.decode('utf-8', errors='ignore').strip()
            
            # Procesar y guardar datos
            numeric_value = process_payload(payload)
            
            with data_lock:
                total_messages += 1
                udp_message_count += 1
                x_data.append(total_messages)
                y_data.append(numeric_value)
            
            print(f"📥 [UDP] De {addr} | Mensajes UDP: {udp_message_count}/{SWITCH_AFTER_MESSAGES} | Bytes: {len(payload)}")
            print(f"   Payload: {payload[:50]}{'...' if len(payload) > 50 else ''}")
            print(f"   Valor numérico: {numeric_value:.2f}")
            
            # Después de algunos mensajes UDP, volver a TCP
            if udp_message_count >= SWITCH_AFTER_MESSAGES:
                print("🔄🔄🔄 ENVIANDO SWITCH_TO_TCP 🔄🔄🔄")
                try:
                    server.sendto(b"SWITCH_TO_TCP", addr)
                    print("✅ Orden SWITCH_TO_TCP enviada")
                    client_address = None  # Permitir nuevo cliente
                    udp_message_count = 0  # ✅ Reiniciar contador
                except Exception as e:
                    print(f"❌ Error enviando SWITCH_TO_TCP: {e}")
                
        except socket.timeout:
            continue
        except Exception as e:
            print(f"❌ Error en UDP: {e}")

def update_plot(frame):
    """Actualiza el gráfico en tiempo real"""
    with data_lock:
        if not x_data:
            return
        
        plt.cla()
        plt.plot(x_data, y_data, 'b-', label='Datos recibidos', linewidth=1)
        plt.plot(x_data, y_data, 'ro', markersize=2, alpha=0.6)
        
        plt.title(f'Certamen 3 - Visualización de Datos\nTotal mensajes: {total_messages} | Cambio cada {SWITCH_AFTER_MESSAGES} mensajes')
        plt.xlabel('Número de Mensaje')
        plt.ylabel('Valor Numérico')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        # Ajustar límites dinámicamente
        if len(y_data) > 0:
            y_min = min(y_data)
            y_max = max(y_data)
            margin = (y_max - y_min) * 0.1
            plt.ylim(y_min - margin, y_max + margin)

def main():
    print("🚀 Iniciando Servidor - Certamen 3 Redes")
    print("=========================================")
    print(f"📊 Cambio de protocolo cada {SWITCH_AFTER_MESSAGES} mensajes")
    print("🔵 TCP Puerto:", TCP_PORT)
    print("🟠 UDP Puerto:", UDP_PORT)
    print()
    
    # Iniciar servidores en threads separados
    tcp_thread = threading.Thread(target=tcp_server, daemon=True)
    udp_thread = threading.Thread(target=udp_server, daemon=True)
    
    tcp_thread.start()
    udp_thread.start()
    
    print("✅ Servidores iniciados. Presiona Ctrl+C para detener.")
    print()
    
    # Configurar gráfico en tiempo real
    plt.figure(figsize=(12, 6))
    ani = animation.FuncAnimation(plt.gcf(), update_plot, interval=1000)
    
    try:
        plt.show()
    except KeyboardInterrupt:
        print("\n🛑 Servidor detenido por usuario")
    except Exception as e:
        print(f"❌ Error en visualización: {e}")

if _name_ == "_main_":
    main()
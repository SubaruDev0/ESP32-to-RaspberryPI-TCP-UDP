import os
import time

def ejecutar_manual():
    """Versión simple que ejecuta los comandos directamente"""
    
    comandos = [
        'echo "🚀 INICIANDO CONFIGURACIÓN DE HOTSPOT"',
        'echo "========================================"',
        '',
        'echo "1️⃣ LIMPIANDO CONEXIONES..."',
        'sudo nmcli con delete "Grupo15_Red" 2>/dev/null || true',
        'sudo nmcli con delete "Hotspot" 2>/dev/null || true',
        'sudo nmcli con delete "wlan0" 2>/dev/null || true',
        '',
        'echo "2️⃣ RESETEANDO INTERFAZ WiFi..."',
        'sudo nmcli dev disconnect wlan0',
        'sudo ip addr flush dev wlan0',
        'sudo ip link set wlan0 down',
        'sudo ip link set wlan0 up',
        'sleep 2',
        '',
        'echo "3️⃣ CREANDO HOTSPOT..."',
        'sudo nmcli dev wifi hotspot ifname wlan0 ssid "Grupo15_Red" password "password123"',
        'sleep 3',
        '',
        'echo "4️⃣ VERIFICANDO ESTADO..."',
        'nmcli connection show --active',
        'ip addr show wlan0',
        '',
        'echo "✅ HOTSPOT CONFIGURADO: Grupo15_Red"'
    ]
    
    for comando in comandos:
        if comando.strip():  # Solo ejecuta comandos no vacíos
            print(f"Ejecutando: {comando}")
            os.system(comando)

if _name_ == "_main_":
    ejecutar_manual()
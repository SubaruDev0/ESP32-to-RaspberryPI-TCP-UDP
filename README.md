# Sistema de Comunicación ESP32-Raspberry Pi (TCP/UDP)

## Descripción
Sistema que permite comunicación entre ESP32 y Raspberry Pi usando TCP y UDP. La Raspberry Pi crea una red WiFi y actúa como servidor, mientras el ESP32 se conecta y envía datos aleatorios cambiando de protocolo según comandos recibidos.

## Configuración de Red

**WiFi Hotspot (Raspberry Pi)**
- SSID: `Grupo15_Red`
- Contraseña: `password123`
- IP Raspberry: `10.42.0.1`

**Puertos**
- TCP: `5000`
- UDP: `5001`

**Comando de cambio**
- TCP → UDP: `SWITCH_TO_UDP` (después de 15 mensajes)
- UDP → TCP: `SWITCH_TO_TCP` (después de 15 mensajes)

## Archivos del Proyecto

### 1. `hotspot.py`
Configura la Raspberry Pi como punto de acceso WiFi.

**Uso:**
```bash
python3 hotspot.py
```

### 2. `server.py`
Servidor que escucha en TCP y UDP, recibe datos, envía comandos de cambio de protocolo y grafica los datos recibidos en tiempo real.

**Características:**
- Recibe conexiones TCP en puerto 5000
- Recibe datagramas UDP en puerto 5001
- Muestra por consola: protocolo, IP origen, puerto, tamaño del mensaje
- Convierte caracteres a ASCII y grafica valores numéricos
- Envía comandos de cambio cada 15 mensajes

**Uso:**
```bash
python3 server.py
```

### 3. `esp32-Redes.ino`
Código para ESP32 que se conecta al WiFi, envía datos aleatorios y cambia entre TCP y UDP según comandos.

**Características:**
- Se conecta a la red WiFi de la Raspberry
- Envía datos aleatorios de 10-512 bytes
- Comienza con TCP
- Cambia a UDP al recibir `SWITCH_TO_UDP`
- Vuelve a TCP al recibir `SWITCH_TO_TCP`
- Envía mensajes cada 500ms

**Carga:**
1. Abrir en Arduino IDE
2. Seleccionar placa ESP32
3. Subir código
4. Abrir monitor serial (115200 baud)

## Manual de Usuario - Guía Paso a Paso

### Preparación Inicial (Solo la primera vez)

**En la Raspberry Pi:**
```bash
sudo apt update
sudo apt install python3 python3-pip network-manager
pip3 install matplotlib
```

**En la PC con ESP32:**
- Instalar Arduino IDE
- Agregar soporte ESP32: `Archivo` → `Preferencias` → URLs adicionales:
  ```
  https://dl.espressif.com/dl/package_esp32_index.json
  ```
- `Herramientas` → `Placa` → `Gestor de tarjetas` → Instalar "ESP32"

---

### Ejecución del Sistema

#### PASO 1: Crear la Red WiFi (Raspberry Pi)

Abrir una terminal y ejecutar:
```bash
python3 hotspot.py
```

Esperar a ver:
```
✅ Hotspot 'Grupo15_Red' creado exitosamente
📡 IP asignada: 10.42.0.1
```

⚠️ **Dejar esta terminal abierta** - El hotspot se desactiva si la cierras.

---

#### PASO 2: Iniciar el Servidor (Raspberry Pi)

Abrir **otra terminal nueva** y ejecutar:
```bash
python3 server.py
```

Debes ver:
```
🚀 Iniciando Servidor - Certamen 3 Redes
🔵 Servidor TCP escuchando en puerto 5000
🟠 Servidor UDP escuchando en puerto 5001
✅ Servidores iniciados. Presiona Ctrl+C para detener.
```

⚠️ **Dejar esta terminal abierta** - Aquí verás los mensajes recibidos.

Se abrirá una ventana con un gráfico vacío que se irá actualizando.

---

#### PASO 3: Programar el ESP32 (Otra PC)

1. **Conectar el ESP32** al puerto USB de la PC

2. **Abrir Arduino IDE** y cargar el archivo `esp32-Redes.ino`

3. **Configurar la placa:**
   - `Herramientas` → `Placa` → `ESP32 Dev Module`
   - `Herramientas` → `Puerto` → Seleccionar el puerto COM del ESP32

4. **Subir el código:**
   - Click en el botón **"Subir"** (flecha derecha) ➡️
   - Esperar a que compile y suba (ver progreso en la parte inferior)
   - Debe aparecer: `Hard resetting via RTS pin...`

5. **Abrir Monitor Serial:**
   - Click en el ícono de lupa 🔍 (esquina superior derecha)
   - O usar: `Herramientas` → `Monitor Serie`
   - **Configurar baudrate a `115200`** (esquina inferior derecha)

---

#### PASO 4: Observar el Funcionamiento

**En el Monitor Serial del ESP32 verás:**
```
🚀 ESP32 - Certamen 3 Redes
Conectando a WiFi 'Grupo15_Red'.....
✅ WiFi conectado - IP: 10.42.0.2
🔄 Conectando al servidor TCP...
✅ Conectado al servidor TCP

📤 [TCP] Enviado: 234 bytes
📤 [TCP] Enviado: 156 bytes
...
🔄🔄🔄 RECIBIDO SWITCH_TO_UDP - CAMBIANDO A UDP 🔄🔄🔄
📤 [UDP] Enviado: 189 bytes
```

**En la terminal del servidor (Raspberry Pi) verás:**
```
✅ Cliente TCP conectado: ('10.42.0.2', 54321)
📥 [TCP] De ('10.42.0.2', 54321) | Mensajes: 1/15 | Bytes: 234
📥 [TCP] De ('10.42.0.2', 54321) | Mensajes: 2/15 | Bytes: 156
...
🔄🔄🔄 ENVIANDO SWITCH_TO_UDP 🔄🔄🔄
📥 [UDP] De ('10.42.0.2', 45678) | Mensajes UDP: 1/15 | Bytes: 189
```

**El gráfico se actualizará en tiempo real** mostrando los valores procesados de los mensajes.

---

### Para Detener Todo

1. **ESP32**: Cerrar Monitor Serial o desconectar USB
2. **Servidor**: Presionar `Ctrl+C` en la terminal del servidor
3. **Hotspot**: Presionar `Ctrl+C` en la terminal del hotspot

## Funcionamiento

```
1. Raspberry Pi crea hotspot WiFi
2. ESP32 se conecta al WiFi
3. ESP32 envía datos por TCP (15 mensajes)
4. Servidor envía SWITCH_TO_UDP
5. ESP32 cambia a UDP (15 mensajes)
6. Servidor envía SWITCH_TO_TCP
7. Se repite el ciclo
```

## Datos Enviados

El ESP32 envía strings aleatorios con:
- Longitud: 10-512 bytes (aleatorio)
- Contenido: Letras (A-Z, a-z) y números (0-9)
- Ejemplo: `aB7kM3pQ9xZnR2fL...`

## Visualización

El servidor procesa los datos:
- **Si son números**: Grafica directamente
- **Si son letras**: Convierte cada carácter a ASCII y grafica el promedio

Muestra gráfico en tiempo real con la evolución de los datos recibidos.

## Salida de Consola

**Servidor (Raspberry Pi):**
```
🚀 Iniciando Servidor - Certamen 3 Redes
🔵 TCP Puerto: 5000
🟠 UDP Puerto: 5001

✅ Cliente TCP conectado: ('10.42.0.2', 54321)
📥 [TCP] De ('10.42.0.2', 54321) | Mensajes: 1/15 | Bytes: 234
🔄🔄🔄 ENVIANDO SWITCH_TO_UDP 🔄🔄🔄
📥 [UDP] De ('10.42.0.2', 45678) | Mensajes UDP: 1/15 | Bytes: 189
```

**ESP32 (Monitor Serial):**
```
✅ WiFi conectado - IP: 10.42.0.2
✅ Conectado al servidor TCP
📤 [TCP] Enviado: 234 bytes
🔄🔄🔄 RECIBIDO SWITCH_TO_UDP - CAMBIANDO A UDP 🔄🔄🔄
📤 [UDP] Enviado: 189 bytes
```

## Solución de Problemas

**ESP32 no conecta:**
- Verificar SSID y contraseña
- Confirmar que hotspot está activo: `nmcli connection show --active`

**No recibe datos:**
- Verificar IP del servidor en código ESP32 (debe ser `10.42.0.1`)
- Revisar puertos (TCP: 5000, UDP: 5001)

**Gráfico no aparece:**
- Instalar matplotlib: `pip3 install matplotlib`
- Ejecutar en entorno con display gráfico

---

**Grupo 15** - Certamen 3 Redes de Computadores
---
Conformado por:
Javier Morales Subaru,
Carlos Bastidas Pereira,
Ignacio Barra Chaparro,
Matias Salazar Oñate,


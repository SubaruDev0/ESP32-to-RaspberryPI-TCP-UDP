#include <WiFi.h>
#include <WiFiUdp.h>

// === CONFIGURACIÓN ===
const char* WIFI_SSID     = "Grupo15_Red";
const char* WIFI_PASSWORD = "password123";
const char* SERVER_IP     = "10.42.0.1";
const uint16_t TCP_PORT   = 5000;
const uint16_t UDP_PORT   = 5001;

// === VARIABLES GLOBALES ===pip 
WiFiClient tcpClient;
WiFiUDP udpClient;

enum Mode { MODE_TCP, MODE_UDP };
Mode currentMode = MODE_TCP;
unsigned long lastSendTime = 0;
const int SEND_INTERVAL = 500; // 500ms entre envíos

// === FUNCIONES ===
void connectToWiFi() {
  if(WiFi.status() == WL_CONNECTED) return;
  
  Serial.print("Conectando a WiFi '");
  Serial.print(WIFI_SSID);
  Serial.println("'...");
  
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println("\n✅ WiFi conectado");
  Serial.print("📱 IP local: ");
  Serial.println(WiFi.localIP());
}

String generateRandomPayload() {
  int length = random(10, 513); // 10-512 bytes
  String payload = "";
  
  for(int i = 0; i < length; i++) {
    // Mezcla de letras, números y algunos símbolos
    char c;
    switch(random(0, 3)) {
      case 0: c = 'A' + random(0, 26); break;  // Mayúsculas
      case 1: c = 'a' + random(0, 26); break;  // Minúsculas  
      case 2: c = '0' + random(0, 10); break;  // Números
    }
    payload += c;
  }
  return payload;
}

bool connectToTCPServer() {
  Serial.println("🔄 Conectando al servidor TCP...");
  if (tcpClient.connect(SERVER_IP, TCP_PORT)) {
    Serial.println("✅ Conectado al servidor TCP");
    return true;
  } else {
    Serial.println("❌ Falló conexión TCP");
    return false;
  }
}

void sendViaTCP() {
  if (!tcpClient.connected()) {
    if (!connectToTCPServer()) return;
  }
  
  String payload = generateRandomPayload();
  tcpClient.println(payload);
  
  Serial.print("📤 [TCP] Enviado: ");
  Serial.print(payload.length());
  Serial.println(" bytes");
  
  // Verificar mensaje de control
  unsigned long start = millis();
  while (millis() - start < 100) { // Ventana de escucha breve
    if (tcpClient.available()) {
      String response = tcpClient.readStringUntil('\n');
      response.trim();
      
      if (response == "SWITCH_TO_UDP") {
        Serial.println("🔄🔄🔄 RECIBIDO SWITCH_TO_UDP - CAMBIANDO A UDP 🔄🔄🔄");
        currentMode = MODE_UDP;
        tcpClient.stop();
        udpClient.begin(UDP_PORT);
        return;
      }
    }
  }
}

void sendViaUDP() {
  String payload = generateRandomPayload();
  
  udpClient.beginPacket(SERVER_IP, UDP_PORT);
  udpClient.print(payload);
  udpClient.endPacket();
  
  Serial.print("📤 [UDP] Enviado: ");
  Serial.print(payload.length());
  Serial.println(" bytes");
  
  // Verificar mensaje de control UDP
  delay(50); // Pequeña pausa para respuesta
  int packetSize = udpClient.parsePacket();
  if (packetSize) {
    String response = "";
    while (udpClient.available()) {
      response += (char)udpClient.read();
    }
    response.trim();
    
    if (response == "SWITCH_TO_TCP") {
      Serial.println("🔄🔄🔄 RECIBIDO SWITCH_TO_TCP - VOLVIENDO A TCP 🔄🔄🔄");
      currentMode = MODE_TCP;
      udpClient.stop();
    }
  }
}

// === SETUP & LOOP ===
void setup() {
  Serial.begin(115200);
  delay(1000);
  
  Serial.println("\n🚀 ESP32 - Certamen 3 Redes");
  Serial.println("=============================");
  
  randomSeed(analogRead(0)); // Semilla aleatoria
  
  connectToWiFi();
  connectToTCPServer();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("⚠️  WiFi desconectado, reconectando...");
    connectToWiFi();
  }
  
  if (millis() - lastSendTime > SEND_INTERVAL) {
    lastSendTime = millis();
    
    if (currentMode == MODE_TCP) {
      sendViaTCP();
    } else {
      sendViaUDP();
    }
  }
  
  delay(10); // Pequeño respiro
}

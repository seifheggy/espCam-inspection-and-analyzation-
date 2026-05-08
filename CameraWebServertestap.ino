#include <WebServer.h>
#include <WiFi.h>
#include <esp32cam.h>
#include "esp_camera.h"

const char* AP_SSID = "ESP32-CAM_AP";
const char* AP_PASS = "12345678";

WebServer server(80);

static auto hiRes = esp32cam::Resolution::find(800, 600);

void serveJpg() {
  auto frame = esp32cam::capture();
  if (frame == nullptr) {
    Serial.println("CAPTURE FAIL");
    server.send(503, "", "");
    return;
  }

  server.setContentLength(frame->size());
  server.send(200, "image/jpeg");
  WiFiClient client = server.client();
  frame->writeTo(client);
}

void handleJpgHi() {
  if (!esp32cam::Camera.changeResolution(hiRes)) {
    Serial.println("SET-HI-RES FAIL");
  }
  serveJpg();
}

void setup() {
  Serial.begin(115200);
  Serial.println();

  bool cameraInitialized = false;
  for (int i = 0; i < 5; i++) {
    using namespace esp32cam;
    Config cfg;
    cfg.setPins(pins::AiThinker);
    cfg.setResolution(hiRes);
    cfg.setBufferCount(4);
    cfg.setJpeg(90);

    if (Camera.begin(cfg)) {
      cameraInitialized = true;
      Serial.println("CAMERA OK");

      // Enable vertical flip
      sensor_t *s = esp_camera_sensor_get();
      if (s != NULL) {
        s->set_vflip(s, 1); // 1 to enable vertical flip
      }
      break;
    } else {
      Serial.println("CAMERA FAIL, retrying...");
      delay(1000);
    }
  }

  if (!cameraInitialized) {
    Serial.println("CAMERA INIT FAILED. Restarting...");
    ESP.restart();
  }

  if (!WiFi.softAP(AP_SSID, AP_PASS)) {
    Serial.println("Failed to start Access Point. Restarting...");
    ESP.restart();
  }
  IPAddress AP_IP = WiFi.softAPIP();
  Serial.println("Access Point started!");
  Serial.print("AP IP Address: ");
  Serial.println(AP_IP);

  server.on("/cam-hi.jpg", handleJpgHi);
  server.begin();
  Serial.println("HTTP server started.");
}

void loop() {
  server.handleClient();
}

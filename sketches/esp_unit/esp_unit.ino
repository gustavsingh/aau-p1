#include <WiFi.h>
#include <SPI.h>
#include <LoRa.h>
#include <HTTPClient.h>


//const char *SSID = "eduroam-2.4Ghz";

// Make sure not to upload your credentials :)
//const char *USER = "#@net.aau.dk";
//const char *PASS = "#";

const char *USER = 0x0;
const char *SSID = "#";
const char *PASS = "#";

const char *WEBSERVER_POST_URL = "http://172.20.10.11:4444/api/data/post";

// Toggle for LoRa module
const bool LORA_ENABLE = true;

// Toggle for Hotspot Mode (clients are isolated on Eduroam)
const bool HOTSPOT_MODE = true;

bool send_data(const char* data) {
  HTTPClient http;
  http.begin(WEBSERVER_POST_URL);
  http.setTimeout(5000);
  http.addHeader("Content-Type", "application/json");

  Serial.println(http.POST(data));

  http.end();

  return true;
}

void setup() {
  Serial.begin(115200);
  Serial.println("Serial Connection Successful!");
  Serial.print("Attempting WiFi connection to \'");
  Serial.print(SSID);
  Serial.println("\'");

  // ENUM for WiFi Client
  WiFi.mode(WIFI_STA);

  if (!HOTSPOT_MODE) WiFi.begin(SSID, WPA2_AUTH_PEAP, USER, USER, PASS);
  else WiFi.begin(SSID, PASS);

  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  
  Serial.println("");
  Serial.print("Successfully connected to WiFi Network \'");
  Serial.print(SSID);
  Serial.println("\'");
  Serial.print("The IP Address of this Host is ");
  Serial.println(WiFi.localIP());
  
  delay(2000);
  Serial.println("");
  Serial.println("Device will now attempt to establish connection with LoRa module...");

  if (LORA_ENABLE) {
    // Sets the LoRa Pins (NSS, RST, DIO0)
    LoRa.setPins(5, 14, 26);

    // Ensure the LoRa device can be found
    if (LoRa.begin(433.575E6) == 0) {
      Serial.println("RA-01 Device could not be found on the ESP 32 Unit");
      while (1) delay(100);
    }

    // Ensure this is the same on Slave/Sender Devices
    LoRa.setSyncWord(0xA5);

    LoRa.setSpreadingFactor(10);
    LoRa.enableCrc(); // Enables Checksum to prevent damaged packets

    Serial.println("RA-01 LoRa Unit was connected successfully");
  }
}


void loop() {
  if (!LORA_ENABLE) return;

  int packetSize = LoRa.parsePacket();
  if (packetSize) {
    String msg;
    while (LoRa.available()) {
      msg += (char)LoRa.read();
    }
    Serial.printf("Received '%s' (RSSI %d dBm, SNR %.1f dB)\n",
                  msg.c_str(), LoRa.packetRssi(), LoRa.packetSnr());

    if (msg.startsWith("{") && msg.endsWith("}")) {
      // Add signal quality to the JSON before forwarding it
      String json = msg.substring(0, msg.length() - 1);
      json += ",\"rssi\":" + String(LoRa.packetRssi()) +
              ",\"snr\":"  + String(LoRa.packetSnr(), 1) + "}";
      send_data(json.c_str());
    } else {
      Serial.println("  Not JSON, skipped");
    }
  }
}

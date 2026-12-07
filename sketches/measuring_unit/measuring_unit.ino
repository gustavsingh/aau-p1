#include <DHT22.h>
#include <SPI.h>
#include <LoRa.h>

#define DHT_pin 4
DHT22 dht(DHT_pin);

const bool LORA_ENABLE = true;

String hwid;
String getHWID() {
  uint64_t mac = ESP.getEfuseMac();
  char id[13];
  // The bytes are stored in reverse order, so print them back to front
  snprintf(id, sizeof(id), "%02X%02X%02X%02X%02X%02X",
           (uint8_t)(mac),       (uint8_t)(mac >> 8),  (uint8_t)(mac >> 16),
           (uint8_t)(mac >> 24), (uint8_t)(mac >> 32), (uint8_t)(mac >> 40));
  return String(id);
}

void setup () {   
  Serial.begin(115200);
  Serial.println("Serial Connection Successful");

  hwid = getHWID();

  delay(2000);
  Serial.println("");
  Serial.println("Device will now attempt to establish connection with LoRa module...");

  if (LORA_ENABLE) {
    LoRa.setPins(5, 14, 26);

    if (LoRa.begin(433.575E6) == 0) {
      Serial.println("RA-01 Device could not be found on the ESP 32 Unit");
      while (1) delay(100);
    }

    LoRa.setTxPower(10);
    LoRa.setSpreadingFactor(10);
    LoRa.enableCrc(); // Enables Checksum to prevent damaged packets
    LoRa.setSyncWord(0xA5);
  }
}

void loop(){
  float temp, humidity, soil_moisture = 0;

  perform_dht_measurements(temp, humidity);
  perform_soil_moisture_measurements(soil_moisture);

  Serial.println("Measurements were performed.");

  if (LORA_ENABLE) {

    // Send Data via LoRa in JSON format

    LoRa.beginPacket();
    LoRa.print("{\"device\":\"");
    LoRa.print(hwid);
    LoRa.print("\",\"temperature\":");
    LoRa.print(temp, 2);
    LoRa.print(",\"humidity\":");
    LoRa.print(humidity, 2);
    LoRa.print(",\"soil_moisture\":");
    LoRa.print(soil_moisture);
    LoRa.print("}");
    LoRa.endPacket();

    Serial.println("Packet was sent.");
  }

  delay(10000);
}

bool perform_dht_measurements(float &temperature, float &humidity) {
  temperature = dht.getTemperature();
  humidity = dht.getHumidity();

  if (dht.getLastError() != dht.OK){
    Serial.print("Error: ");
    Serial.println(dht.getLastError());
    return false;
  }
  Serial.print("Humidity: ");
  Serial.print(humidity,2);
  Serial.print("\n");

  Serial.print("Temperature: ");
  Serial.print(temperature,2);
  Serial.print("\n");

  return true;
}

bool perform_soil_moisture_measurements(float &moisture) {
  return false;
}

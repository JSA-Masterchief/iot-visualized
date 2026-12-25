// Mount the microSD card on the shield and write one line to /hello.txt.
// CS is GPIO0 (D3) by default. The SPI pins are the D1 mini's own: SCK D5 (GPIO14), MISO D6 (GPIO12),
// MOSI D7 (GPIO13). The SD library ships with the ESP8266 core, so nothing else needs installing.
#include <SD.h>

const int CS_PIN = D3;

void setup() {
  Serial.begin(115200);
  if (!SD.begin(CS_PIN)) {
    Serial.println("SD card init failed. Check the card and the CS jumper.");
    while (true) {
      delay(1000);
    }
  }
  Serial.println("SD card ready.");
  File f = SD.open("/hello.txt", FILE_WRITE);
  if (f) {
    f.println("hello from the D1 mini");
    f.close();
    Serial.println("Wrote /hello.txt");
  } else {
    Serial.println("Could not open /hello.txt for writing.");
  }
}

void loop() {
}

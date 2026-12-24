// Print the GPS's NMEA sentences on the serial monitor (9600 baud).
// Wiring: VIN -> 5V, GND -> GND, TX -> D2 (GPS sends to the Uno), RX -> D3 (Uno sends to the GPS).
#include <SoftwareSerial.h>

SoftwareSerial gps(2, 3);   // RX pin (from GPS TX), TX pin (to GPS RX)

void setup() {
  Serial.begin(9600);
  gps.begin(9600);
}

void loop() {
  while (gps.available()) {
    Serial.write(gps.read());
  }
}

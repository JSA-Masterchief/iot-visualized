// Print the GPS sentences
// Copies the GPS unit's text output (NMEA sentences) to the Serial Monitor.
// Uses SoftwareSerial, which comes with the AVR core. The docs give 9600 baud as the default.
// Wiring: UART_RX (yellow) -> D2, UART_TX (white) -> D3
// If no text appears, swap the two wires: the docs label them UART_RX and UART_TX.
#include <SoftwareSerial.h>
SoftwareSerial gps(2, 3);  // receives on D2, sends on D3

void setup() {
  Serial.begin(9600);
  gps.begin(9600);
  Serial.println("Waiting for GPS sentences...");
}

void loop() {
  while (gps.available()) {
    Serial.write(gps.read());
  }
}

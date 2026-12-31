// Unit GPS SMA: prints the NMEA sentences from the AT6668 at 115200 baud (the docs' default).
// The docs give NMEA0183 4.1; this sketch only prints what the Unit sends.
// Wiring: Grove black to GND, red to 5V. White (UART_TX from the unit) to D2, yellow (UART_RX to the unit) to D3.
// SoftwareSerial on D2 (RX) and D3 (TX): the Uno's one hardware UART is kept for the USB console.
#include <SoftwareSerial.h>

SoftwareSerial unit(2, 3);   // RX, TX

void setup() {
  Serial.begin(9600);
  unit.begin(115200);
}

void loop() {
  while (unit.available()) Serial.write(unit.read());
  while (Serial.available()) unit.write(Serial.read());
}

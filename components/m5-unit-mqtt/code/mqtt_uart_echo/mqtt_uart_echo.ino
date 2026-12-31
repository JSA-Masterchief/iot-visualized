// Unit MQTT: shows the UART wiring on PORT C at 9600 baud. Commands need CR LF at the end (docs).
// The MQTT command list is in the docs' Protocol section; this sketch only forwards bytes.
// Wiring: Grove black to GND, red to 5V. White (UART_TX from the unit) to D2, yellow (UART_RX to the unit) to D3.
// SoftwareSerial on D2 (RX) and D3 (TX): the Uno's one hardware UART is kept for the USB console.
#include <SoftwareSerial.h>

SoftwareSerial unit(2, 3);   // RX, TX

void setup() {
  Serial.begin(9600);
  unit.begin(9600);
}

void loop() {
  while (unit.available()) Serial.write(unit.read());
  while (Serial.available()) unit.write(Serial.read());
}

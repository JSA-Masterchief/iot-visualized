// Unit CatM GNSS: sends AT and prints the reply. The Unit's RX needs 3.3 V logic: use a level shifter.
// The UART is 3.3V TTL per the docs. Do not drive the Unit's RX from a 5 V pin without a shifter.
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

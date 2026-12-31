// Unit Cat1-CN: sends AT to the ML307R module and prints the reply.
// Send AT and read the reply; the Cat.1 commands are in the module's manual.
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
  static unsigned long last = 0;
  if (millis() - last > 3000) { unit.print("AT\r\n"); last = millis(); }
}

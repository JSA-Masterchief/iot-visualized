// Print the fingerprint unit's bytes
// Prints every byte the fingerprint unit sends, in hex, from a software serial port.
// Wiring: the unit's UART_TX (white) -> D2 (the board receives on D2), the unit's UART_RX (yellow) -> D3 (the board
// sends on D3), plus 5V and GND. The docs do not confirm this direction: if no bytes arrive, swap the yellow and white wires. The docs give 19200 baud, 8 data bits, 1 stop bit, no parity.
// This sketch only prints what the unit sends. Its command frames are not in the docs text read for this part.
#include <SoftwareSerial.h>
SoftwareSerial finger(2, 3);  // RX on D2, TX on D3

void setup() {
  Serial.begin(9600);
  finger.begin(19200);
  Serial.println("Listening to the fingerprint unit at 19200 baud");
}

void loop() {
  while (finger.available()) {
    byte b = finger.read();
    if (b < 16) Serial.print("0");
    Serial.print(b, HEX);
    Serial.print(" ");
  }
}

// Print the raw bytes from the Grove capacitive fingerprint sensor (UART).
// Wiring from the wiki's table: module TX (yellow) -> D2, module RX (white) -> D3, 5V or 3.3V red, GND black.
// The GD32 command protocol is in the vendor manual, not on the wiki page. This sketch only prints what arrives.
#include <SoftwareSerial.h>

SoftwareSerial finger(2, 3);   // RX = D2 (module TX), TX = D3 (module RX)

void setup() {
  Serial.begin(9600);
  finger.begin(9600);    // baud rate is not stated on the wiki page; change it to the module's rate
  Serial.println("Waiting for bytes from the fingerprint module.");
}

void loop() {
  while (finger.available()) {
    byte b = finger.read();
    if (b < 16) Serial.print('0');
    Serial.print(b, HEX);
    Serial.print(' ');
  }
  delay(20);
}

// Print the raw bytes from a Grove 125 kHz RFID reader (TTL, 9600 8N1, per the wiki).
// Wiring from the wiki's table: reader TX (yellow) -> D2, reader RX (white) -> D3, 5V red, GND black.
// The frame layout (header, card ID, checksum) is not described on the wiki page; this sketch prints the bytes.
#include <SoftwareSerial.h>

SoftwareSerial rfid(2, 3);   // RX = D2 (reader TX), TX = D3 (reader RX)

void setup() {
  Serial.begin(9600);
  rfid.begin(9600);
  Serial.println("Hold a 125 kHz card near the coil.");
}

void loop() {
  while (rfid.available()) {
    byte b = rfid.read();
    if (b < 16) Serial.print('0');
    Serial.print(b, HEX);
    Serial.print(' ');
  }
  delay(20);
}

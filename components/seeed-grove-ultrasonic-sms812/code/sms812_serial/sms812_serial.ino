// Print the raw data frames from the Seeed SMS812 ultrasonic radar (UART).
// The wiki's pin table: Tx (sensor output) -> D2 (board RX), Rx (sensor input) -> D3 (board TX), VCC 3.3V, GND.
// The frame format is not described on the wiki page; this sketch prints the bytes.
#include <SoftwareSerial.h>

SoftwareSerial radar(2, 3);   // RX = D2 (sensor Tx), TX = D3 (sensor Rx)

void setup() {
  Serial.begin(9600);
  radar.begin(9600);    // baud rate is not stated on the wiki page; change it to the sensor's rate
  Serial.println("Reading raw SMS812 frames.");
}

void loop() {
  while (radar.available()) {
    byte b = radar.read();
    if (b < 16) Serial.print('0');
    Serial.print(b, HEX);
    Serial.print(' ');
  }
  delay(20);
}

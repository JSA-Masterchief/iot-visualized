// Echo bytes that arrive on the 2-CH UART to Ethernet module's UART1 to the USB serial monitor.
// Uses SoftwareSerial on D2 (RX, from the module's TXD1) and D3 (TX, to the module's RXD1), because the
// Uno's hardware UART pins D0 and D1 are the USB link. SoftwareSerial ships with the core: no library install.
// 9600 baud is an example. Set the module's UART1 baud rate to the same value with its host software.
#include <SoftwareSerial.h>

SoftwareSerial module(2, 3);   // RX = D2, TX = D3

void setup() {
  Serial.begin(9600);
  module.begin(9600);
}

void loop() {
  while (module.available() > 0) {
    Serial.write(module.read());
  }
}

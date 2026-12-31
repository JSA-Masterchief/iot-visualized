// Dump the bytes the URM13 sends in its default UART mode, using a software serial port.
// C/T (sensor TX) is on D2, which is the software RX; D/R (sensor RX) is on D3, the software TX.
// The wiki's pin table says the UART is Modbus-RTU, but this page gives no baud rate or frame layout.
// 9600 is a starting guess: check the URM13 tutorial, then change it below.
#include <SoftwareSerial.h>

SoftwareSerial urm(2, 3);

void setup() {
  Serial.begin(9600);
  urm.begin(9600);
}

void loop() {
  while (urm.available()) {
    byte b = urm.read();
    Serial.print(b, HEX);
    Serial.print(' ');
  }
  Serial.println();
  delay(500);
}

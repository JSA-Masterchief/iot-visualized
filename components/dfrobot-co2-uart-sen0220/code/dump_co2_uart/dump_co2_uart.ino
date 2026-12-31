// Dump the bytes the SEN0220 sends on its serial line, using a software serial port on D2 (sensor TX) and D3.
// The wiki's specification gives UART output but not the frame format or baud rate on this page.
// The baud rate here is a starting guess: check the sensor's tutorial, then change it below.
#include <SoftwareSerial.h>

SoftwareSerial co2(2, 3);   // RX on D2 (sensor TX), TX on D3 (sensor RX)

void setup() {
  Serial.begin(9600);
  co2.begin(9600);
  Serial.println("waiting for the 3 minute preheat before readings are valid");
}

void loop() {
  while (co2.available()) {
    byte b = co2.read();
    Serial.print(b, HEX);
    Serial.print(' ');
  }
  Serial.println();
  delay(1000);
}

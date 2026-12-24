// MAX232 on SoftwareSerial: echo between the USB serial monitor and an RS-232 device.
// Wiring: T1IN <- D3, R1OUT -> D2, VCC -> 5V, GND -> GND, four 1 uF capacitors per the datasheet,
//         T1OUT/R1IN -> the DB9 connector

#include <SoftwareSerial.h>

SoftwareSerial rs232(2, 3);    // RX, TX

void setup() {
  Serial.begin(9600);
  rs232.begin(9600);
}

void loop() {
  if (rs232.available()) Serial.write(rs232.read());
  if (Serial.available()) rs232.write(Serial.read());
}

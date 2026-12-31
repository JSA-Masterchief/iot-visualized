// Loop-back test for the RS232 Pal: send text out channel 1 and read it back. Join the HV side T1 and R1 pins with a wire.
// Wiring: VIN -> 5V, GND -> GND, LV side T1 <- D11 (Arduino TX), LV side R1 -> D10 (Arduino RX).

#include <SoftwareSerial.h>

SoftwareSerial rs(10, 11);   // RX on D10, TX on D11

void setup() {
  Serial.begin(9600);
  rs.begin(9600);
}

void loop() {
  rs.println("hello RS-232");
  delay(200);
  while (rs.available()) Serial.write(rs.read());
  delay(1000);
}

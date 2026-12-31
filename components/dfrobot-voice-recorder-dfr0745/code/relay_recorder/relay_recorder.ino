// Relay bytes between the Serial Monitor and the DFR0745 recorder on a software serial port.
// The module's TX goes to D2 (software RX) and its RX comes from D3 (software TX).
// The wiki's page gives no command set or baud rate, so 9600 is a starting guess: check the tutorial and change it below.
#include <SoftwareSerial.h>

SoftwareSerial recorder(2, 3);   // RX on D2 (module TX), TX on D3 (module RX)

void setup() {
  Serial.begin(9600);
  recorder.begin(9600);
}

void loop() {
  while (Serial.available()) {
    recorder.write(Serial.read());
  }
  while (recorder.available()) {
    Serial.write(recorder.read());
  }
}

// MAX485 transceiver: send text on an RS-485 bus
// Half-duplex RS-485: DE and RE are tied together and driven by one pin. High = transmit, low = receive.
// Wiring: RO -> D10 (Uno RX), DI -> D11 (Uno TX), DE and RE -> D2, VCC -> 5V, GND -> GND, A and B to the bus
// (a 120 Ohm resistor across A and B at each end of the cable).

#include <SoftwareSerial.h>

SoftwareSerial bus(10, 11);   // RX, TX
const int DIR_PIN = 2;

void setup() {
  pinMode(DIR_PIN, OUTPUT);
  digitalWrite(DIR_PIN, LOW);   // listen
  bus.begin(9600);
}

void loop() {
  digitalWrite(DIR_PIN, HIGH);  // talk
  bus.println("hello from the Uno");
  bus.flush();
  delay(2);                     // let the last bit leave before releasing the bus
  digitalWrite(DIR_PIN, LOW);   // listen again
  delay(1000);
}

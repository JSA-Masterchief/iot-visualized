// FT232RL on the Uno's SoftwareSerial
// A USB-to-serial chip has no code of its own: the PC sees a COM port and the Uno talks to the chip's TXD/RXD pins.
// This sketch echoes back every byte that arrives from the chip, so a terminal on the PC shows what you type.
// Wiring: chip TXD -> D10 (Uno RX), chip RXD -> D11 (Uno TX), GND to GND, VCC and VCCIO -> 5V, TEST -> GND, 100 nF from 3V3OUT to GND.

#include <SoftwareSerial.h>

SoftwareSerial link(10, 11);   // RX, TX

void setup() {
  link.begin(9600);
}

void loop() {
  if (link.available()) {
    link.write(link.read());
  }
}

// CH340C on the Uno's SoftwareSerial
// A USB-to-serial chip has no code of its own: the PC sees a COM port and the Uno talks to the chip's TXD/RXD pins.
// This sketch runs on the Uno and echoes back every byte that arrives from the chip, so a terminal on the PC
// shows what you type. SoftwareSerial is used so the Uno's own USB serial stays free.
// Wiring: chip TXD -> D10 (Uno RX), chip RXD -> D11 (Uno TX), GND to GND, VCC -> 5V and V3 -> 0.1 uF to GND.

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

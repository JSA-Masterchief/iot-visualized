// IR remote logger: print the protocol and raw code of every button pressed on a remote.
// Wiring: OUT -> D2, GND -> GND_1, VS -> 5V
// Library: IRremote (version 4 or newer)

#include <IRremote.hpp>

const int IR_PIN = 2;

void setup() {
  Serial.begin(9600);
  IrReceiver.begin(IR_PIN);
  Serial.println("point a remote at the receiver and press buttons");
}

void loop() {
  if (IrReceiver.decode()) {
    IrReceiver.printIRResultShort(&Serial);
    Serial.print("raw code: 0x");
    Serial.println(IrReceiver.decodedIRData.decodedRawData, HEX);
    IrReceiver.resume();              // ready for the next code
  }
}

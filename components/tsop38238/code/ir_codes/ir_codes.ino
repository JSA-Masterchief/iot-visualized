// Print the code of every remote button you press.
// Wiring: OUT -> D2, GND -> GND, VS -> 5V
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
    IrReceiver.resume();
  }
}

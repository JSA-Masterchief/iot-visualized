// Send an NEC remote-control code with an IR LED.
// Wiring: D3 -> 1 kOhm -> PN2222A base; emitter -> GND; collector -> IR LED cathode;
//         IR LED anode -> 47 Ohm -> 5V
// Library: IRremote (version 4 or newer)

#include <IRremote.hpp>

void setup() {
  IrSender.begin(3);
}

void loop() {
  IrSender.sendNEC(0x00, 0x45, 0);      // address 0, command 0x45 (a common 'power' code)
  delay(2000);
}

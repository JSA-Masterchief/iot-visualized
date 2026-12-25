// Play track 1 from the microSD card, at volume 15 of 30. The DFRobotDFPlayerMini library provides the calls.
// Wiring (Uno): DFPlayer RX (pin 2) <- D11 through 1 kOhm, DFPlayer TX (pin 3) -> D10,
// DFPlayer VCC (pin 1) -> 5V, DFPlayer GND (pin 7) -> GND. Speaker across SPK1 (pin 8) and SPK2 (pin 6).
#include <SoftwareSerial.h>
#include <DFRobotDFPlayerMini.h>

SoftwareSerial mySerial(10, 11);  // RX (from the module's TX), TX (to the module's RX)
DFRobotDFPlayerMini player;

void setup() {
  Serial.begin(9600);
  mySerial.begin(9600);
  if (!player.begin(mySerial)) {
    Serial.println("DFPlayer not found: check the wiring and the microSD card");
    while (true) {
    }
  }
  player.volume(15);
  player.play(1);
}

void loop() {
}

// Tic stepper controller over TTL serial: move to position 200, wait, then back to 0. Repeats.
// Wiring: Uno D10 (RX) <- Tic TX, Uno D11 (TX) -> Tic RX, Uno GND -> Tic GND. The Tic is powered on VIN and USB.
// Needs the Pololu Tic library (Library Manager name: Tic). The motor must be wired to A1/A2/B1/B2 before VIN is powered.

#include <SoftwareSerial.h>
#include <Tic.h>

SoftwareSerial ticSerial(10, 11);
TicSerial tic(ticSerial);

void waitForPosition(int32_t target) {
  do {
    tic.resetCommandTimeout();
    delay(20);
  } while (tic.getCurrentPosition() != target);
}

void setup() {
  ticSerial.begin(9600);
  delay(20);
  tic.exitSafeStart();
}

void loop() {
  tic.setTargetPosition(200);
  waitForPosition(200);
  tic.setTargetPosition(0);
  waitForPosition(0);
}

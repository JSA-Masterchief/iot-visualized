// Drive a 28BYJ-48 unipolar stepper through a ULN2003A (half-step sequence).
// Wiring: IN1..IN4 -> D8..D11, E -> GND, COM -> motor supply (5 V),
//         OUT1..OUT4 -> motor coils, motor red wire -> 5 V

const int PINS[4] = {8, 9, 10, 11};
const byte SEQ[8] = {0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001};

void setup() {
  for (int i = 0; i < 4; i++) pinMode(PINS[i], OUTPUT);
}

void loop() {
  for (long s = 0; s < 4096; s++) {            // about one turn of the output shaft
    for (int i = 0; i < 4; i++) digitalWrite(PINS[i], bitRead(SEQ[s % 8], i));
    delayMicroseconds(1200);
  }
  delay(1000);
}

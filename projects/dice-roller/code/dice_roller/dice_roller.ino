// Electronic dice on a common-cathode 7-segment digit.
// Wiring: segments a..g -> 220 Ohm -> D2..D8 (a on D2, g on D8); COM_3 -> GND_1
//         roll button on D10 (other leg to GND_2)

const int SEG[7] = {2, 3, 4, 5, 6, 7, 8};                 // a b c d e f g
const byte FACE[7] = {0, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D};  // bit 0 = a ... bit 6 = g; faces 1 to 6
const int ROLL = 10;

void show(int face) {
  for (int s = 0; s < 7; s++) digitalWrite(SEG[s], (FACE[face] >> s) & 1);
}

void setup() {
  for (int s = 0; s < 7; s++) pinMode(SEG[s], OUTPUT);
  pinMode(ROLL, INPUT_PULLUP);
  randomSeed(analogRead(A5));
}

void loop() {
  if (digitalRead(ROLL) == LOW) {
    delay(30);                                           // debounce
    for (int i = 0; i < 12; i++) {                       // tumble through the faces
      show(random(1, 7));
      delay(40 + i * 12);                                // and slow down
    }
    show(random(1, 7));
    while (digitalRead(ROLL) == LOW) delay(10);          // wait for release
  }
  delay(10);
}

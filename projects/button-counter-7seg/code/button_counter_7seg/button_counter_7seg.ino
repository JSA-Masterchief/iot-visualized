// Button counter: each press of the button on D10 adds one, shown on a common-cathode 7-segment digit.
// Wiring: segments a..g -> D2..D8 and dp -> D9, each through 220 Ohm; COM (pin 3) -> GND_1
//         button one leg -> D10, the diagonal leg -> GND_2 (internal pull-up, no resistor)

const int SEG[8] = {2, 3, 4, 5, 6, 7, 8, 9};       // a b c d e f g dp
const int BUTTON = 10;
const byte DIGITS[10] = {                           // bit 0 = a ... bit 6 = g
  0b0111111, 0b0000110, 0b1011011, 0b1001111, 0b1100110,
  0b1101101, 0b1111101, 0b0000111, 0b1111111, 0b1101111
};

int count = 0;
int lastStable = HIGH, lastRead = HIGH;
unsigned long changedAt = 0;

void show(int d) {
  for (int s = 0; s < 7; s++) digitalWrite(SEG[s], (DIGITS[d] >> s) & 1);
  digitalWrite(SEG[7], LOW);                        // decimal point off
}

void setup() {
  for (int i = 0; i < 8; i++) pinMode(SEG[i], OUTPUT);
  pinMode(BUTTON, INPUT_PULLUP);                    // reads HIGH when released, LOW when pressed
  show(0);
}

void loop() {
  int r = digitalRead(BUTTON);
  if (r != lastRead) {
    changedAt = millis();
    lastRead = r;
  }
  if (millis() - changedAt > 25 && r != lastStable) {   // steady for 25 ms
    lastStable = r;
    if (r == LOW) {                                     // pressed
      count++;
      show(count % 10);
    }
  }
}

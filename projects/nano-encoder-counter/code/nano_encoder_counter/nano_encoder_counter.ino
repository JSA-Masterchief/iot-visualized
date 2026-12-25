// Encoder counter: turn the knob to count 0 to 9 on one 7-segment digit; press it to reset.
// Wiring: encoder A -> D2, B -> D3, C -> GND_1, SW1 -> D4, SW2 -> GND_2
//         digit segments A..G, DP -> D5..D12 through 220 Ohm each (in that order), COM_3 -> GND_1
// Libraries: none

const int PIN_A = 2;
const int PIN_B = 3;
const int PIN_SW = 4;
const int SEG_PIN[8] = {5, 6, 7, 8, 9, 10, 11, 12};   // a b c d e f g dp, bit 0 to bit 7

// Bit 0 = a ... bit 6 = g, bit 7 = dp. A 1 lights the segment.
const byte DIGIT[10] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};

int count = 0;
int lastA;

void show(int n) {
  byte bits = DIGIT[n];
  for (int i = 0; i < 8; i++) digitalWrite(SEG_PIN[i], bitRead(bits, i));
}

void setup() {
  pinMode(PIN_A, INPUT_PULLUP);
  pinMode(PIN_B, INPUT_PULLUP);
  pinMode(PIN_SW, INPUT_PULLUP);
  for (int i = 0; i < 8; i++) pinMode(SEG_PIN[i], OUTPUT);
  lastA = digitalRead(PIN_A);
  show(count);
}

void loop() {
  int a = digitalRead(PIN_A);
  if (a != lastA) {
    lastA = a;
    if (a == LOW) {                        // falling edge on A: B says which way
      if (digitalRead(PIN_B) == HIGH) count = (count + 1) % 10;
      else count = (count + 9) % 10;
      show(count);
      delay(2);
    }
  }
  if (digitalRead(PIN_SW) == LOW) {
    delay(30);
    while (digitalRead(PIN_SW) == LOW) {}
    count = 0;
    show(count);
  }
}

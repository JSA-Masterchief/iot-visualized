// Switch relay channels 1 to 8 on GP21 down to GP14, one at a time (wiki table). Library-free.
// The wiki does not state the control polarity: if the relays are on at start-up, swap HIGH and LOW.
const int CH[8] = {21, 20, 19, 18, 17, 16, 15, 14};

void setup() {
  for (int i = 0; i < 8; i++) {
    pinMode(CH[i], OUTPUT);
    digitalWrite(CH[i], LOW);
  }
}

void loop() {
  for (int i = 0; i < 8; i++) {
    digitalWrite(CH[i], HIGH);
    delay(500);
    digitalWrite(CH[i], LOW);
  }
}

// Switch the four SBC-SSR01 solid state relay channels from Arduino pins 4-7, one after the other.
// A HIGH level (3.3 - 5 V) switches a channel on, LOW (0 - 2.5 V) off (Joy-IT datasheet).
// The load side is mains: only a qualified electrician may wire it.
const int CH[4] = {4, 5, 6, 7};

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(CH[i], OUTPUT);
    digitalWrite(CH[i], LOW);
  }
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(CH[i], HIGH);
    delay(5000);
    digitalWrite(CH[i], LOW);
  }
}

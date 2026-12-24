// Count rotary encoder steps and print direction; the push switch resets the count.
// Wiring: A -> D2, B -> D3, C -> GND, SW1 -> D4, SW2 -> GND (all INPUT_PULLUP)

volatile long count = 0;

void onA() {
  if (digitalRead(2) == digitalRead(3)) count--; else count++;
}

void setup() {
  pinMode(2, INPUT_PULLUP); pinMode(3, INPUT_PULLUP); pinMode(4, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(2), onA, CHANGE);
  Serial.begin(9600);
}

void loop() {
  static long last = 0;
  if (!digitalRead(4)) count = 0;
  if (count != last) { Serial.println(count); last = count; }
}

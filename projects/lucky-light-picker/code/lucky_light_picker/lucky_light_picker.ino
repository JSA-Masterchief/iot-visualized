// Lucky light picker: lights chase, slow down and stop on one at random.
// Wiring: LEDs on D2, D3, D4 through 220 Ohm each, cathodes to GND_1
//         button on D5 (other leg GND_2)

const int LEDS[3] = {2, 3, 4};
const int GO = 5;

void allOff() {
  for (int i = 0; i < 3; i++) digitalWrite(LEDS[i], LOW);
}

void setup() {
  for (int i = 0; i < 3; i++) pinMode(LEDS[i], OUTPUT);
  pinMode(GO, INPUT_PULLUP);
  randomSeed(analogRead(A5));
}

void loop() {
  if (digitalRead(GO) == LOW) {
    delay(30);
    int winner = random(3);
    for (int step = 0; step < 12 + winner; step++) {   // chase, then slow down
      int i = step % 3;
      allOff();
      digitalWrite(LEDS[i], HIGH);
      delay(60 + step * 15);
    }
    allOff();
    digitalWrite(LEDS[winner], HIGH);
    delay(2000);
    allOff();
    while (digitalRead(GO) == LOW) delay(10);
  }
  delay(10);
}

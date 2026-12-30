// Rotary volume knob: turning the knob raises or lowers a level from 0 to 5 shown by five LEDs.
// Wiring: encoder A -> D2, B -> D3, C -> GND_1, SW1 (press) -> D4, SW2 -> GND_2
//         LEDs on D5..D9 through 220 Ohm each, cathodes to GND_3

const int ENC_A = 2;
const int ENC_B = 3;
const int PRESS = 4;
const int LEDS[5] = {5, 6, 7, 8, 9};
int level = 0;
int lastA = HIGH;

void showLevel() {
  for (int i = 0; i < 5; i++) digitalWrite(LEDS[i], i < level ? HIGH : LOW);
}

void setup() {
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  pinMode(PRESS, INPUT_PULLUP);
  for (int i = 0; i < 5; i++) pinMode(LEDS[i], OUTPUT);
  Serial.begin(9600);
  showLevel();
}

void loop() {
  int a = digitalRead(ENC_A);
  if (a != lastA) {                      // an edge on A: the direction comes from B
    if (a == LOW) {                      // act on the falling edge only
      if (digitalRead(ENC_B) == HIGH) level++;
      else level--;
      level = constrain(level, 0, 5);
      showLevel();
      Serial.println(level);
    }
    delay(2);                            // debounce
  }
  lastA = a;

  if (digitalRead(PRESS) == LOW) {
    delay(30);
    level = 0;
    showLevel();
    while (digitalRead(PRESS) == LOW) delay(10);
  }
}

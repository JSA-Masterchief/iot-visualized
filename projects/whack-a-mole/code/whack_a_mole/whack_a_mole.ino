// Whack-a-mole: one of three lights comes on; press its button before it goes out.
// Wiring: LEDs on D2, D3, D4 (220 Ohm each, cathodes to GND_1)
//         buttons on D5, D6, D7 (other legs to GND_2); buzzer SIG -> D8, VCC -> 5V, GND -> GND_3

const int MOLE[3] = {2, 3, 4};
const int WHACK[3] = {5, 6, 7};
const int BUZZER = 8;
const unsigned long WINDOW_MS = 1000;   // time to press
int score = 0;

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(MOLE[i], OUTPUT);
    pinMode(WHACK[i], INPUT_PULLUP);
  }
  randomSeed(analogRead(A5));
  Serial.begin(9600);
}

void loop() {
  int m = random(3);
  digitalWrite(MOLE[m], HIGH);
  unsigned long start = millis();
  bool hit = false;
  while (millis() - start < WINDOW_MS && !hit) {
    if (digitalRead(WHACK[m]) == LOW) hit = true;
  }
  digitalWrite(MOLE[m], LOW);
  if (hit) {
    score++;
    tone(BUZZER, 1800, 80);
  } else {
    tone(BUZZER, 300, 200);
  }
  Serial.print("score: ");
  Serial.println(score);
  delay(random(300, 800));
}

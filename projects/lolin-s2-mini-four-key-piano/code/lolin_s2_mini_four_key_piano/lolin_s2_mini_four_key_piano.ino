// Four-key piano on a LOLIN S2 Mini: buttons on GPIO10-13 (to GND), passive buzzer on GPIO14.
const int KEY_PINS[4] = {10, 11, 12, 13};
const int BUZZ_PIN = 14;
const int NOTES[4] = {262, 294, 330, 392};     // C4, D4, E4, G4
const char *NAMES[4] = {"C", "D", "E", "G"};

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 4; i++) pinMode(KEY_PINS[i], INPUT_PULLUP);
}

void loop() {
  int lowest = -1;
  int pressed = 0;
  for (int i = 0; i < 4; i++) {
    if (digitalRead(KEY_PINS[i]) == LOW) {
      pressed++;
      if (lowest < 0) lowest = i;
    }
  }
  if (pressed == 0) {
    noTone(BUZZ_PIN);
    delay(10);
    return;
  }
  if (pressed == 1) {
    for (int i = 0; i < 4; i++) {
      if (digitalRead(KEY_PINS[i]) == LOW) {
        tone(BUZZ_PIN, NOTES[i]);
        Serial.println(NAMES[i]);
        delay(120);
        break;
      }
    }
  } else {
    // two or more keys: play the lowest and highest pressed notes in turn
    int highest = lowest;
    for (int i = 0; i < 4; i++) if (digitalRead(KEY_PINS[i]) == LOW) highest = i;
    tone(BUZZ_PIN, NOTES[lowest]);
    delay(120);
    tone(BUZZ_PIN, NOTES[highest]);
    delay(120);
    Serial.print(NAMES[lowest]); Serial.println(NAMES[highest]);
  }
  noTone(BUZZ_PIN);
  delay(10);
}

// Three-note piano for the Arduino Nano 33 BLE Rev2.
// Buttons on D2, D3 and D4 play C4, D4 and E4 on a passive buzzer on D9.
// Pressing the first two buttons together plays a short tune.
const int KEY_PINS[3] = {2, 3, 4};
const int BUZZER_PIN = 9;
const int NOTES[3] = {262, 294, 330};     // C4, D4, E4 in hertz
const int TUNE[3] = {0, 1, 2};            // indices into NOTES

bool lastState[3] = {HIGH, HIGH, HIGH};

void playTune() {
  for (int i = 0; i < 3; i++) {
    tone(BUZZER_PIN, NOTES[TUNE[i]], 250);
    delay(300);
  }
  noTone(BUZZER_PIN);
}

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(KEY_PINS[i], INPUT_PULLUP);
  }
  pinMode(BUZZER_PIN, OUTPUT);
}

void loop() {
  bool pressed[3];
  for (int i = 0; i < 3; i++) {
    pressed[i] = (digitalRead(KEY_PINS[i]) == LOW);
  }

  if (pressed[0] && pressed[1]) {
    playTune();
    delay(300);
    return;
  }

  int held = -1;
  for (int i = 0; i < 3; i++) {
    if (pressed[i]) {
      held = i;
      break;
    }
  }

  if (held >= 0) {
    tone(BUZZER_PIN, NOTES[held]);
  } else {
    noTone(BUZZER_PIN);
  }

  delay(10);
}

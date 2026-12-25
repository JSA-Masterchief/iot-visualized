// Button melody: a push button plays a short tune on a speaker driven by PWM on GPIO14.
// Wiring: speaker to GPIO14 through 100 Ohm and to GND. Button between GPIO17 and GND.
const int SPEAKER_PIN = 14;
const int BUTTON_PIN = 17;
const int NOTE_MS = 180;
const int NOTES[] = {523, 587, 659, 698, 784, 659, 523};   // C5 D5 E5 F5 G5 E5 C5
const int NOTE_COUNT = sizeof(NOTES) / sizeof(NOTES[0]);

void playTune() {
  Serial.println("Playing");
  for (int i = 0; i < NOTE_COUNT; i++) {
    ledcWriteTone(SPEAKER_PIN, NOTES[i]);
    delay(NOTE_MS);
    ledcWrite(SPEAKER_PIN, 0);   // silence between notes
    delay(30);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(BUTTON_PIN, INPUT_PULLUP);   // pressed = LOW
  ledcAttach(SPEAKER_PIN, 2000, 8);
  ledcWrite(SPEAKER_PIN, 0);
}

void loop() {
  if (digitalRead(BUTTON_PIN) == LOW) {
    playTune();
    delay(500);                        // ignore the button while the tune and the bounce pass
  }
}

// Doorbell: one press plays a two-note ding-dong on a Grove buzzer.
// Wiring: button leg 1a -> D2, diagonal leg 2b -> GND_1
//         Grove buzzer VCC -> 5V, GND -> GND_2, SIG -> D6
// Libraries: none (tone() is built in)

const int BUTTON_PIN = 2;
const int BUZZER_PIN = 6;
const int DING_HZ = 659;                      // E5
const int DONG_HZ = 523;                      // C5

void chime() {
  tone(BUZZER_PIN, DING_HZ);
  delay(400);
  tone(BUZZER_PIN, DONG_HZ);
  delay(600);
  noTone(BUZZER_PIN);
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);          // pressed reads LOW
}

void loop() {
  if (digitalRead(BUTTON_PIN) == LOW) {
    delay(30);                                // debounce
    chime();
    while (digitalRead(BUTTON_PIN) == LOW) {} // one chime per press
  }
}

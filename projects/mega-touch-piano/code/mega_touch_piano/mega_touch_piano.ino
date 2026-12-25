// Four-note touch piano: hold a touch pad to play its note on a Grove buzzer.
// Wiring: touch pads 1..4: VCC -> 5V, GND -> GND_T, SIG -> D22, D24, D26, D28
//         Grove buzzer VCC -> 5V, GND -> GND_B1, SIG -> D6
// Libraries: none (tone() is built in)

const int N = 4;
const int TOUCH_PIN[N] = {22, 24, 26, 28};
const int NOTE_HZ[N] = {262, 294, 330, 349};     // C4, D4, E4, F4
const int BUZZER_PIN = 6;

void setup() {
  for (int i = 0; i < N; i++) pinMode(TOUCH_PIN[i], INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
}

void loop() {
  int playing = -1;
  for (int i = 0; i < N; i++) {                  // the lowest-numbered touched pad wins
    if (digitalRead(TOUCH_PIN[i]) == HIGH) {
      playing = i;
      break;
    }
  }
  if (playing >= 0) tone(BUZZER_PIN, NOTE_HZ[playing]);
  else noTone(BUZZER_PIN);
  delay(20);
}

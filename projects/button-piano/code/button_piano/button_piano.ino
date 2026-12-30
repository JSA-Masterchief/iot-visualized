// Button piano: four buttons play four notes on a buzzer while they are held.
// Wiring: buttons on D2, D3, D4, D5 (other legs to GND_1); buzzer SIG -> D8, VCC -> 5V, GND -> GND_2

const int KEYS[4] = {2, 3, 4, 5};
const int NOTES[4] = {262, 294, 330, 392};     // C4, D4, E4, G4 in Hz
const int BUZZER = 8;
int playing = -1;

void setup() {
  for (int i = 0; i < 4; i++) pinMode(KEYS[i], INPUT_PULLUP);   // pressed reads LOW
}

void loop() {
  int now = -1;
  for (int i = 0; i < 4; i++) {
    if (digitalRead(KEYS[i]) == LOW) {
      now = i;
      break;
    }
  }
  if (now != playing) {
    playing = now;
    if (playing >= 0) tone(BUZZER, NOTES[playing]);
    else noTone(BUZZER);
  }
  delay(5);
}

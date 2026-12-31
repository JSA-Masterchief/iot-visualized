// Button melody on the Pico. UP GP14, DOWN GP16, PLAY GP17 (inputs with pull-ups,
// pressed = LOW). Passive buzzer on GP15 plays with tone().
const int UP_PIN = 14;
const int BUZZER_PIN = 15;
const int DOWN_PIN = 16;
const int PLAY_PIN = 17;

const int NOTE_COUNT = 8;
const int NOTES[NOTE_COUNT] = {262, 294, 330, 349, 392, 440, 494, 523};   // C4 to C5
const char* NOTE_NAMES[NOTE_COUNT] = {"C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"};
const int TUNE[] = {0, 2, 4, 7, 4, 2, 0};   // indexes into NOTES
const int TUNE_LEN = 7;

int current = 0;
bool lastUp = HIGH, lastDown = HIGH, lastPlay = HIGH;

void playNote(int index) {
  tone(BUZZER_PIN, NOTES[index], 250);
  Serial.println(NOTE_NAMES[index]);
  delay(280);
}

void setup() {
  pinMode(UP_PIN, INPUT_PULLUP);
  pinMode(DOWN_PIN, INPUT_PULLUP);
  pinMode(PLAY_PIN, INPUT_PULLUP);
  Serial.begin(115200);
}

void loop() {
  bool up = digitalRead(UP_PIN);
  bool down = digitalRead(DOWN_PIN);
  bool play = digitalRead(PLAY_PIN);

  if (lastUp == HIGH && up == LOW) {
    current = (current + 1) % NOTE_COUNT;
    playNote(current);
    delay(120);
  }
  if (lastDown == HIGH && down == LOW) {
    current = (current + NOTE_COUNT - 1) % NOTE_COUNT;
    playNote(current);
    delay(120);
  }
  if (lastPlay == HIGH && play == LOW) {
    for (int i = 0; i < TUNE_LEN; i++) playNote(TUNE[i]);
    delay(120);
  }

  lastUp = up;
  lastDown = down;
  lastPlay = play;
  delay(10);
}

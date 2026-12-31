// Keypad piano on the Pico. Keypad rows GP6-GP9, columns GP10-GP13. Passive buzzer on GP15.
// Keys 1 to 9 and 0 play notes; A plays a scale and B plays a short tune.
#include <Keypad.h>

const byte ROWS = 4, COLS = 4;
char keys[ROWS][COLS] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};
byte rowPins[ROWS] = {6, 7, 8, 9};
byte colPins[COLS] = {10, 11, 12, 13};
Keypad keypad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

const int BUZZER_PIN = 15;
const int NOTE_COUNT = 10;
// Keys 1-9 then 0: C4 D4 E4 F4 G4 A4 B4 C5 D5 E5
const int NOTES[NOTE_COUNT] = {262, 294, 330, 349, 392, 440, 494, 523, 587, 659};
const int SCALE[] = {262, 294, 330, 349, 392, 440, 494, 523};
// Hot Cross Buns: E D C, E D C, C C C C, D D D D, E D C
const int TUNE[] = {330, 294, 262, 330, 294, 262, 262, 262, 262, 262, 294, 294, 294, 294, 330, 294, 262};
const int TUNE_LEN = 17;

void play(int hz, int ms) {
  tone(BUZZER_PIN, hz, ms);
  delay(ms + 30);
}

int indexOf(char k) {
  if (k == '0') return 9;
  if (k >= '1' && k <= '9') return k - '1';
  return -1;
}

void setup() {
  Serial.begin(115200);
}

void loop() {
  char k = keypad.getKey();
  if (!k) return;

  int i = indexOf(k);
  if (i >= 0) {
    play(NOTES[i], 250);
    Serial.print("key ");
    Serial.println(k);
  } else if (k == 'A') {
    for (int n = 0; n < 8; n++) play(SCALE[n], 180);
  } else if (k == 'B') {
    for (int n = 0; n < TUNE_LEN; n++) play(TUNE[n], 300);
  }
}

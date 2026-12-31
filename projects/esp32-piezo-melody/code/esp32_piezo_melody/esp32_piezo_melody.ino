// Two-button melody box on an ESP32 DevKitM-1.
// Buttons on GPIO13 and GPIO14 (pull-up, to GND). Piezo on GPIO25.

const int TUNE1_BTN = 13;
const int TUNE2_BTN = 14;
const int PIEZO_PIN = 25;

const int NOTE_C5 = 523, NOTE_D5 = 587, NOTE_E5 = 659, NOTE_F5 = 698, NOTE_G5 = 784, NOTE_A5 = 880;

struct Note { int freq; int ms; };
const Note TUNE1[] = {{NOTE_C5, 150}, {NOTE_E5, 150}, {NOTE_G5, 150}, {NOTE_E5, 150}, {NOTE_G5, 300}, {0, 80}, {NOTE_G5, 300}};
const Note TUNE2[] = {{NOTE_G5, 120}, {NOTE_A5, 120}, {NOTE_G5, 120}, {NOTE_F5, 120}, {NOTE_E5, 120}, {NOTE_D5, 120}, {NOTE_C5, 360}};
const int TUNE1_LEN = sizeof(TUNE1) / sizeof(TUNE1[0]);
const int TUNE2_LEN = sizeof(TUNE2) / sizeof(TUNE2[0]);

bool last1 = HIGH, last2 = HIGH;

void playNote(int freq, int ms) {
  if (freq > 0) ledcWriteTone(PIEZO_PIN, freq);
  delay(ms);
  ledcWriteTone(PIEZO_PIN, 0);
  delay(30);
}

void playTune(const Note *notes, int len) {
  for (int i = 0; i < len; i++) playNote(notes[i].freq, notes[i].ms);
}

void setup() {
  Serial.begin(115200);
  pinMode(TUNE1_BTN, INPUT_PULLUP);
  pinMode(TUNE2_BTN, INPUT_PULLUP);
  ledcAttach(PIEZO_PIN, 1000, 8);
  ledcWriteTone(PIEZO_PIN, 0);
}

void loop() {
  bool b1 = digitalRead(TUNE1_BTN);
  bool b2 = digitalRead(TUNE2_BTN);

  // Holding a button repeats its tune until you let go.
  if (b1 == LOW) {
    playTune(TUNE1, TUNE1_LEN);
    delay(200);
  } else if (b2 == LOW) {
    playTune(TUNE2, TUNE2_LEN);
    delay(200);
  }
  last1 = b1;
  last2 = b2;
  delay(10);
}

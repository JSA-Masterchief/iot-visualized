// Morse keyer: press for a dot or dash, pause for a letter, and the decoded text prints on the Serial Monitor.
// Wiring: key on D2 (other leg GND_1); LED anode -> 220 Ohm -> D9, cathode -> GND_2
//         buzzer SIG -> D6, VCC -> 5V, GND -> GND_3

const int KEY = 2;
const int LIGHT = 9;
const int BEEP = 6;
const unsigned long DOT_MS = 250;      // presses shorter than this are dots
const unsigned long LETTER_GAP_MS = 700;

String symbols = "";
unsigned long pressStart = 0;
unsigned long releaseTime = 0;
bool wasPressed = false;

// Morse table for A to Z (dots = '.', dashes = '-').
const char* TABLE[26] = {
  ".-", "-...", "-.-.", "-..", ".", "..-.", "--.", "....", "..", ".---", "-.-", ".-..", "--",
  "-.", "---", ".--.", "--.-", ".-.", "...", "-", "..-", "...-", ".--", "-..-", "-.--", "--.."
};

char decode(const String& s) {
  for (int i = 0; i < 26; i++) {
    if (s == TABLE[i]) return 'A' + i;
  }
  return '?';
}

void setup() {
  pinMode(KEY, INPUT_PULLUP);
  pinMode(LIGHT, OUTPUT);
  Serial.begin(9600);
  Serial.println("Press the key. Pause to end a letter.");
}

void loop() {
  bool pressed = (digitalRead(KEY) == LOW);
  if (pressed && !wasPressed) {               // key goes down
    pressStart = millis();
    digitalWrite(LIGHT, HIGH);
    tone(BEEP, 700);
  }
  if (!pressed && wasPressed) {               // key comes up
    unsigned long length = millis() - pressStart;
    symbols += (length < DOT_MS) ? '.' : '-';
    digitalWrite(LIGHT, LOW);
    noTone(BEEP);
    releaseTime = millis();
  }
  if (!pressed && symbols.length() > 0 && millis() - releaseTime > LETTER_GAP_MS) {
    char c = decode(symbols);
    Serial.print(c);
    symbols = "";
  }
  wasPressed = pressed;
  delay(5);
}

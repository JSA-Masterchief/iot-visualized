// Morse decoder: tap the key in Morse code, the LCD shows the text.
// Wiring: key one leg -> D2, diagonal leg -> GND_1 (INPUT_PULLUP, press reads LOW)
//         buzzer + -> D8, - -> GND_2 (sidetone while the key is down)
//         LCD (I2C, 0x27) VCC -> 5V, GND -> GND_3, SDA -> SDA, SCL -> SCL

#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <string.h>

const int KEY_PIN = 2;
const int BUZZER_PIN = 8;
const int SIDETONE_HZ = 700;
const unsigned long DOT_MAX_MS = 250;      // presses shorter than this are dots
const unsigned long LETTER_GAP_MS = 600;   // a pause this long ends a letter
const unsigned long WORD_GAP_MS = 1400;    // a pause this long adds a space
const unsigned long CLEAR_MS = 3000;       // hold the key this long to clear the screen
const unsigned long DEBOUNCE_MS = 15;

const char CHARS[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
const char* CODES[36] = {
  ".-", "-...", "-.-.", "-..", ".", "..-.", "--.", "....", "..", ".---",
  "-.-", ".-..", "--", "-.", "---", ".--.", "--.-", ".-.", "...", "-",
  "..-", "...-", ".--", "-..-", "-.--", "--..",
  "-----", ".----", "..---", "...--", "....-", ".....", "-....", "--...", "---..", "----."
};

LiquidCrystal_I2C lcd(0x27, 16, 2);

char symbols[8];
int symbolCount = 0;
char text[64];
int textLen = 0;

bool keyDown = false;
bool stableLevel = HIGH;
bool rawLevel = HIGH;
unsigned long rawChangedAt = 0;
unsigned long pressStart = 0;
unsigned long lastRelease = 0;
bool spaceDone = true;
bool clearedThisPress = false;

// Debounced key state: true while the key is held down.
bool keyHeld() {
  bool raw = digitalRead(KEY_PIN);
  unsigned long now = millis();
  if (raw != rawLevel) {
    rawLevel = raw;
    rawChangedAt = now;
  }
  if (now - rawChangedAt >= DEBOUNCE_MS) {
    stableLevel = rawLevel;
  }
  return stableLevel == LOW;
}

char decodeSymbols() {
  symbols[symbolCount] = '\0';
  for (int i = 0; i < 36; i++) {
    if (strcmp(symbols, CODES[i]) == 0) {
      return CHARS[i];
    }
  }
  return '?';
}

void appendText(char c) {
  if (textLen == 63) {
    memmove(text, text + 1, 62);   // drop the oldest character
    textLen = 62;
  }
  text[textLen++] = c;
  text[textLen] = '\0';
}

void showText() {
  int start = textLen > 16 ? textLen - 16 : 0;
  lcd.setCursor(0, 0);
  for (int i = start; i < start + 16; i++) {
    lcd.print(i < textLen ? text[i] : ' ');
  }
  lcd.setCursor(0, 1);
  lcd.print("now: ");
  for (int i = 0; i < symbolCount; i++) {
    lcd.print(symbols[i]);
  }
  for (int i = symbolCount; i < 11; i++) {
    lcd.print(' ');
  }
}

void setup() {
  pinMode(KEY_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("Morse decoder");
  delay(1000);
  lcd.clear();
  showText();
  lastRelease = millis();
}

void loop() {
  unsigned long now = millis();
  bool down = keyHeld();

  if (down && !keyDown) {
    keyDown = true;
    pressStart = now;
    clearedThisPress = false;
    tone(BUZZER_PIN, SIDETONE_HZ);
  }

  // Holding the key long enough clears everything and ignores the rest of this press.
  if (down && keyDown && !clearedThisPress && now - pressStart >= CLEAR_MS) {
    clearedThisPress = true;
    textLen = 0;
    text[0] = '\0';
    symbolCount = 0;
    lcd.clear();
    showText();
  }

  if (!down && keyDown) {
    keyDown = false;
    noTone(BUZZER_PIN);
    lastRelease = now;
    spaceDone = false;
    if (!clearedThisPress && symbolCount < 7) {
      unsigned long length = now - pressStart;
      symbols[symbolCount++] = (length < DOT_MAX_MS) ? '.' : '-';
    }
    showText();
  }

  // A pause ends a letter; a longer pause adds a space.
  if (!keyDown && symbolCount > 0 && now - lastRelease >= LETTER_GAP_MS) {
    appendText(decodeSymbols());
    symbolCount = 0;
    showText();
  }
  if (!keyDown && !spaceDone && now - lastRelease >= WORD_GAP_MS) {
    spaceDone = true;
    if (textLen > 0 && text[textLen - 1] != ' ') {
      appendText(' ');
      showText();
    }
  }
}

// Keypad countdown timer on a Nano Every. Type MMSS (four digits), # starts, * cancels.
// At zero the buzzer beeps and the LED blinks until * is pressed.
#include <Keypad.h>
#include <LiquidCrystal.h>

const byte ROWS = 4;
const byte COLS = 3;
char keymap[ROWS][COLS] = {
  {'1', '2', '3'},
  {'4', '5', '6'},
  {'7', '8', '9'},
  {'*', '0', '#'}
};
byte rowPins[ROWS] = {2, 3, 4, 5};
byte colPins[COLS] = {6, 7, 8};
Keypad pad = Keypad(makeKeymap(keymap), rowPins, colPins, ROWS, COLS);

LiquidCrystal lcd(9, 10, 11, 12, A0, A1);
const byte BUZZ_PIN = A2;
const byte LED_PIN = A3;

unsigned long typed = 0;          // MMSS as typed
bool running = false;
bool alarming = false;
unsigned long endAt = 0;
unsigned long lastBlink = 0;
bool blinkOn = false;
long lastShown = -1;

void showTime(unsigned long secs) {
  char buf[17];
  sprintf(buf, "%02lu:%02lu", secs / 60, secs % 60);
  lcd.setCursor(0, 1);
  lcd.print(buf);
}

void showTyped() {
  char buf[17];
  sprintf(buf, "Set %02lu:%02lu", typed / 100, typed % 100);
  lcd.setCursor(0, 1);
  lcd.print("                ");
  lcd.setCursor(0, 1);
  lcd.print(buf);
}

void setup() {
  pinMode(BUZZ_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  lcd.begin(16, 2);
  lcd.print("Countdown timer");
  lcd.setCursor(0, 1);
  lcd.print("Type MMSS then #");
}

void loop() {
  char k = pad.getKey();
  if (k) {
    if (k >= '0' && k <= '9' && !running) {
      typed = (typed * 10 + (k - '0')) % 10000;   // keep the last four digits
      showTyped();
    } else if (k == '#' && !running && typed > 0) {
      unsigned long secs = (typed / 100) * 60 + typed % 100;
      endAt = millis() + secs * 1000UL;
      running = true;
      lcd.setCursor(0, 0);
      lcd.print("Counting down   ");
    } else if (k == '*') {
      running = false;
      alarming = false;
      typed = 0;
      digitalWrite(BUZZ_PIN, LOW);
      digitalWrite(LED_PIN, LOW);
      lcd.setCursor(0, 0);
      lcd.print("Countdown timer ");
      lcd.setCursor(0, 1);
      lcd.print("Type MMSS then #");
    }
  }

  if (running) {
    unsigned long now = millis();
    if (now >= endAt) {
      running = false;
      alarming = true;
      lcd.setCursor(0, 0);
      lcd.print("Time is up!     ");
      showTime(0);
    } else {
      unsigned long left = (endAt - now + 999) / 1000;
      if ((long)left != lastShown) {
        showTime(left);
        lastShown = left;
      }
    }
  }

  if (alarming && millis() - lastBlink >= 300) {
    lastBlink = millis();
    blinkOn = !blinkOn;
    digitalWrite(LED_PIN, blinkOn ? HIGH : LOW);
    if (blinkOn) tone(BUZZ_PIN, 2300, 250);
  }
  delay(20);
}

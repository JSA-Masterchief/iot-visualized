// Egg timer on a Grove quad alphanumeric display (HT16K33 at 0x71).
// Pick button D2 adds a minute (wraps after 15), go button D3 starts or pauses, buzzer D12.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

Adafruit_AlphaNum4 alpha4 = Adafruit_AlphaNum4();

const int PIN_PICK = 2;
const int PIN_GO = 3;
const int PIN_BUZZ = 12;

const int MAX_MINUTES = 15;

int chosenMinutes = 0;
long secondsLeft = 0;
bool running = false;
bool finished = false;
unsigned long lastTickMs = 0;
unsigned long buzzUntilMs = 0;
unsigned long lastBeepToggleMs = 0;
bool buzzState = false;
bool lastPick = HIGH;
bool lastGo = HIGH;

void showDigits(int mm, int ss) {
  alpha4.writeDigitAscii(0, '0' + (mm / 10) % 10);
  alpha4.writeDigitAscii(1, '0' + mm % 10);
  alpha4.writeDigitAscii(2, '0' + (ss / 10) % 10);
  alpha4.writeDigitAscii(3, '0' + ss % 10);
  alpha4.writeDisplay();
}

void refreshScreen() {
  if (running || secondsLeft > 0 || finished) {
    showDigits(secondsLeft / 60, secondsLeft % 60);
  } else {
    showDigits(chosenMinutes, 0);
  }
}

void checkButtons() {
  bool pick = digitalRead(PIN_PICK);
  bool go = digitalRead(PIN_GO);

  if (lastPick == HIGH && pick == LOW && !running) {
    chosenMinutes = (chosenMinutes + 1) % (MAX_MINUTES + 1);
    secondsLeft = chosenMinutes * 60L;
    finished = false;
  }
  if (lastGo == HIGH && go == LOW) {
    if (secondsLeft > 0) {
      running = !running;
      lastTickMs = millis();
    }
  }
  lastPick = pick;
  lastGo = go;
}

void tick() {
  if (!running) return;
  if (millis() - lastTickMs >= 1000) {
    lastTickMs = millis();
    secondsLeft--;
    if (secondsLeft <= 0) {
      secondsLeft = 0;
      running = false;
      finished = true;
      buzzUntilMs = millis() + 3000;
    }
  }
}

void buzzer() {
  if (!finished) {
    digitalWrite(PIN_BUZZ, LOW);
    return;
  }
  if (millis() < buzzUntilMs) {
    if (millis() - lastBeepToggleMs > 250) {
      lastBeepToggleMs = millis();
      buzzState = !buzzState;
      digitalWrite(PIN_BUZZ, buzzState ? HIGH : LOW);
    }
  } else {
    digitalWrite(PIN_BUZZ, LOW);
  }
}

void setup() {
  pinMode(PIN_PICK, INPUT_PULLUP);
  pinMode(PIN_GO, INPUT_PULLUP);
  pinMode(PIN_BUZZ, OUTPUT);
  digitalWrite(PIN_BUZZ, LOW);

  alpha4.begin(0x71);
  alpha4.setBrightness(8);
  showDigits(0, 0);
}

void loop() {
  checkButtons();
  tick();
  buzzer();

  static unsigned long lastDraw = 0;
  if (millis() - lastDraw > 200) {
    lastDraw = millis();
    refreshScreen();
  }
  delay(10);
}

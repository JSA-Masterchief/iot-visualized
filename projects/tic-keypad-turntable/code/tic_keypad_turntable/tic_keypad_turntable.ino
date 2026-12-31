// Keypad turntable: a 3x4 keypad types a step target, a Tic T500 moves the NEMA 14 stepper there.
// Wiring: Tic TX -> D10, Tic RX -> D11 (SoftwareSerial), keypad rows D9..D6, columns D5..D3,
// LCD on SDA/SCL (address 0x27), LED on D13 through a resistor.

#include <SoftwareSerial.h>
#include <Tic.h>
#include <Keypad.h>
#include <LiquidCrystal_I2C.h>

SoftwareSerial ticSerial(10, 11);     // RX = D10 (Tic TX), TX = D11 (Tic RX)
TicSerial tic(ticSerial);

LiquidCrystal_I2C lcd(0x27, 16, 2);

const byte ROWS = 4;
const byte COLS = 3;
char keys[ROWS][COLS] = {
  {'1', '2', '3'},
  {'4', '5', '6'},
  {'7', '8', '9'},
  {'*', '0', '#'}
};
byte rowPins[ROWS] = {9, 8, 7, 6};
byte colPins[COLS] = {5, 4, 3};
Keypad pad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

const int PIN_LED = 13;
const long MAX_STEPS = 4000;

long entry = 0;          // digits being typed
long target = 0;         // where the motor should go
long position = 0;       // last position read from the Tic
unsigned long lastScreen = 0;
unsigned long limitShownUntil = 0;

void showScreen() {
  lcd.setCursor(0, 0);
  if (millis() < limitShownUntil) {
    lcd.print("LIMIT           ");
  } else {
    lcd.print("TARGET ");
    lcd.print(target);
    lcd.print("        ");
  }
  lcd.setCursor(0, 1);
  lcd.print("NOW    ");
  lcd.print(position);
  lcd.print("        ");
}

void handleKey(char k) {
  if (k >= '0' && k <= '9') {
    entry = entry * 10 + (k - '0');
    if (entry > MAX_STEPS) {
      entry = 0;
      limitShownUntil = millis() + 1500;
    }
  } else if (k == '*') {
    if (entry == 0) {
      tic.haltAndSetPosition(0);      // current position becomes zero
      target = 0;
    }
    entry = 0;
  } else if (k == '#') {
    if (entry > MAX_STEPS) {
      limitShownUntil = millis() + 1500;
    } else {
      target = entry;
      tic.setTargetPosition(target);
    }
    entry = 0;
  }
}

void setup() {
  pinMode(PIN_LED, OUTPUT);
  lcd.init();
  lcd.backlight();
  lcd.print("Turntable ready");

  ticSerial.begin(9600);
  delay(20);
  tic.energize();
  tic.exitSafeStart();
  tic.haltAndSetPosition(0);
}

void loop() {
  tic.resetCommandTimeout();          // the Tic stops if no command arrives for a second

  char k = pad.getKey();
  if (k) handleKey(k);

  if (millis() - lastScreen > 250) {
    lastScreen = millis();
    position = tic.getCurrentPosition();
    digitalWrite(PIN_LED, position != target ? HIGH : LOW);
    showScreen();
  }
}

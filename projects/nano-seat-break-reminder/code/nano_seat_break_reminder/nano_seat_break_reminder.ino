// Sit-stand reminder: pressure strip on A0, LCD on A4 (SDA) / A5 (SCL) at 0x27, buzzer D9, LED D13.

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

const int PIN_PAD = A0;
const int PIN_BUZZ = 9;
const int PIN_LED = 13;

const int SIT_LEVEL = 300;        // raw reading above this means someone is sitting
const int STAND_LEVEL = 220;      // below this means the seat is empty (hysteresis)
const unsigned long SIT_LIMIT_S = 60;   // change to 1500 for a 25 minute reminder

bool seated = false;
int seats = 0;
unsigned long seatedSinceMs = 0;
unsigned long lastDrawMs = 0;
unsigned long buzzUntilMs = 0;
bool buzzOn = false;
unsigned long lastToggleMs = 0;

void setup() {
  pinMode(PIN_BUZZ, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_BUZZ, LOW);
  digitalWrite(PIN_LED, LOW);

  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("SEATS 0");
  lcd.setCursor(0, 1);
  lcd.print("STANDING");
}

void updateSeat() {
  int raw = analogRead(PIN_PAD);
  if (!seated && raw >= SIT_LEVEL) {
    seated = true;
    seats++;
    seatedSinceMs = millis();
    digitalWrite(PIN_LED, HIGH);
  } else if (seated && raw <= STAND_LEVEL) {
    seated = false;
    digitalWrite(PIN_LED, LOW);
    digitalWrite(PIN_BUZZ, LOW);
    buzzUntilMs = 0;
  }
}

void buzzer() {
  if (!seated) return;
  unsigned long seatedS = (millis() - seatedSinceMs) / 1000;
  if (seatedS < SIT_LIMIT_S) return;

  // beep for half a second, then wait half a second, until the person stands
  if (millis() - lastToggleMs > 500) {
    lastToggleMs = millis();
    buzzOn = !buzzOn;
    digitalWrite(PIN_BUZZ, buzzOn ? HIGH : LOW);
  }
}

void drawScreen() {
  lcd.setCursor(0, 0);
  lcd.print("SEATS ");
  lcd.print(seats);
  lcd.print("        ");
  lcd.setCursor(0, 1);
  if (!seated) {
    lcd.print("STANDING        ");
    return;
  }
  unsigned long seatedS = (millis() - seatedSinceMs) / 1000;
  if (seatedS >= SIT_LIMIT_S) {
    lcd.print("STAND UP!       ");
  } else {
    lcd.print("SEATED ");
    lcd.print(seatedS);
    lcd.print("s       ");
  }
}

void loop() {
  updateSeat();
  buzzer();
  if (millis() - lastDrawMs > 250) {
    lastDrawMs = millis();
    drawScreen();
  }
  delay(20);
}

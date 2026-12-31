// Fan thermostat on an Arduino Nano: DS18B20 on D4 (OneWire), keypad rows D5..D8 and columns D9..D11,
// relay on D12 (fan), buzzer on A0, 16x2 LCD on A4 (SDA) / A5 (SCL) at 0x27.
// Type two digits and # to set the setpoint (10 to 40 C).

#include <Wire.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <Keypad.h>
#include <LiquidCrystal_I2C.h>

const int PIN_PROBE = 4;
const int PIN_RELAY = 12;
const int PIN_BUZZ = A0;

OneWire wire(PIN_PROBE);
DallasTemperature probe(&wire);
LiquidCrystal_I2C lcd(0x27, 16, 2);

const byte ROWS = 4;
const byte COLS = 3;
char keys[ROWS][COLS] = {
  {'1', '2', '3'},
  {'4', '5', '6'},
  {'7', '8', '9'},
  {'*', '0', '#'}
};
byte rowPins[ROWS] = {5, 6, 7, 8};
byte colPins[COLS] = {9, 10, 11};
Keypad pad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

const float HYSTERESIS = 1.0;      // fan on above setpoint + 1, off below setpoint - 1
const float ALARM_MARGIN = 8.0;    // buzzer above setpoint + 8

int setpoint = 25;
int typed = 0;
int typedDigits = 0;
float roomC = 0;
bool fanOn = false;
unsigned long lastReadMs = 0;
unsigned long lastScreenMs = 0;
unsigned long lastBeepMs = 0;
bool beepOn = false;

void handleKey(char k) {
  if (k >= '0' && k <= '9') {
    if (typedDigits < 2) {
      typed = typed * 10 + (k - '0');
      typedDigits++;
    }
  } else if (k == '#') {
    if (typed >= 10 && typed <= 40) {
      setpoint = typed;
    }
    typed = 0;
    typedDigits = 0;
  } else if (k == '*') {
    typed = 0;
    typedDigits = 0;
  }
}

void updateFan() {
  if (!fanOn && roomC > setpoint + HYSTERESIS) fanOn = true;
  if (fanOn && roomC < setpoint - HYSTERESIS) fanOn = false;
  digitalWrite(PIN_RELAY, fanOn ? HIGH : LOW);
}

void updateBuzzer() {
  if (roomC < setpoint + ALARM_MARGIN) {
    digitalWrite(PIN_BUZZ, LOW);
    beepOn = false;
    return;
  }
  if (millis() - lastBeepMs > 250) {
    lastBeepMs = millis();
    beepOn = !beepOn;
    digitalWrite(PIN_BUZZ, beepOn ? HIGH : LOW);
  }
}

void drawScreen() {
  lcd.setCursor(0, 0);
  lcd.print("ROOM ");
  lcd.print(roomC, 1);
  lcd.print(" C    ");
  lcd.setCursor(0, 1);
  if (typedDigits > 0) {
    lcd.print("set? ");
    lcd.print(typed);
    lcd.print(" press #    ");
  } else {
    lcd.print("SET ");
    lcd.print(setpoint);
    lcd.print(fanOn ? " FAN ON     " : " FAN OFF    ");
  }
}

void setup() {
  pinMode(PIN_RELAY, OUTPUT);
  pinMode(PIN_BUZZ, OUTPUT);
  digitalWrite(PIN_RELAY, LOW);
  digitalWrite(PIN_BUZZ, LOW);

  probe.begin();
  lcd.init();
  lcd.backlight();
  lcd.print("Fan thermostat");
  delay(800);
  lcd.clear();
}

void loop() {
  char k = pad.getKey();
  if (k) handleKey(k);

  if (millis() - lastReadMs > 1000) {
    lastReadMs = millis();
    probe.requestTemperatures();
    float t = probe.getTempCByIndex(0);
    if (t > -100) roomC = t;          // -127 means the probe did not answer
  }

  updateFan();
  updateBuzzer();

  if (millis() - lastScreenMs > 250) {
    lastScreenMs = millis();
    drawScreen();
  }
  delay(10);
}

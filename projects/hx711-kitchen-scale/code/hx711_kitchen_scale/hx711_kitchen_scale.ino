// Kitchen scale: HX711 load cell amplifier (DT D2, SCK D3), keypad rows D4..D7, columns D8..D10,
// buzzer D12, LED D13, 16x2 LCD on I2C (0x27). Calibration is saved in EEPROM.
// Keys: # tares (empty scale = zero). Type a known weight in grams, then * to calibrate.

#include <Wire.h>
#include <EEPROM.h>
#include <HX711.h>
#include <Keypad.h>
#include <LiquidCrystal_I2C.h>

const int PIN_DT = 2;
const int PIN_SCK = 3;
const int PIN_BUZZ = 12;
const int PIN_LED = 13;

HX711 scale;
LiquidCrystal_I2C lcd(0x27, 16, 2);

const byte ROWS = 4;
const byte COLS = 3;
char keys[ROWS][COLS] = {
  {'1', '2', '3'},
  {'4', '5', '6'},
  {'7', '8', '9'},
  {'*', '0', '#'}
};
byte rowPins[ROWS] = {4, 5, 6, 7};
byte colPins[COLS] = {8, 9, 10};
Keypad pad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

const int EEPROM_FACTOR = 0;       // float, 4 bytes
const int EEPROM_MAGIC = 8;        // uint16 marker that says the factor is valid
const uint16_t MAGIC = 0xBEEF;

const int HISTORY = 8;
float history[HISTORY];
int historyNext = 0;
int historyCount = 0;
bool haveCalibration = false;
float grams = 0;
long typedGrams = 0;
unsigned long lastReadMs = 0;
unsigned long lastBeepMs = 0;
bool stable = false;
bool beepOn = false;

void showMessage(const char *top, const char *bottom) {
  lcd.setCursor(0, 0);
  lcd.print(top);
  lcd.print("                ");
  lcd.setCursor(0, 1);
  lcd.print(bottom);
  lcd.print("                ");
}

void saveCalibration(float factor) {
  EEPROM.put(EEPROM_FACTOR, factor);
  EEPROM.put(EEPROM_MAGIC, MAGIC);
}

bool loadCalibration(float &factor) {
  uint16_t marker = 0;
  EEPROM.get(EEPROM_MAGIC, marker);
  if (marker != MAGIC) return false;
  EEPROM.get(EEPROM_FACTOR, factor);
  return factor != 0;
}

void handleKey(char k) {
  if (k >= '0' && k <= '9') {
    typedGrams = typedGrams * 10 + (k - '0');
    if (typedGrams > 5000) typedGrams = 0;     // the cell takes up to 1 kg; ignore silly values
  } else if (k == '#') {
    scale.tare(10);                            // the current load becomes zero
    typedGrams = 0;
    showMessage("zeroed", "put weight, type g");
  } else if (k == '*') {
    if (typedGrams <= 0) {
      showMessage("type grams first", "then press *");
      return;
    }
    long raw = scale.get_value(10);            // reading above the zero point
    float factor = (float)raw / (float)typedGrams;
    if (factor != 0) {
      scale.set_scale(factor);
      saveCalibration(factor);
      haveCalibration = true;
      showMessage("calibrated", "saved to EEPROM");
    }
    typedGrams = 0;
  }
}

void readWeight() {
  if (!scale.is_ready()) return;
  grams = scale.get_units(1);
  history[historyNext] = grams;
  historyNext = (historyNext + 1) % HISTORY;
  if (historyCount < HISTORY) historyCount++;

  float lo = history[0];
  float hi = history[0];
  for (int i = 0; i < historyCount; i++) {
    if (history[i] < lo) lo = history[i];
    if (history[i] > hi) hi = history[i];
  }
  stable = historyCount == HISTORY && (hi - lo) < 2.0;
}

void updateOutputs() {
  digitalWrite(PIN_LED, stable ? HIGH : LOW);
  if (!stable) {
    digitalWrite(PIN_BUZZ, LOW);
    beepOn = false;
    return;
  }
  // one short beep when the reading first settles
  if (!beepOn && millis() - lastBeepMs > 1500) {
    beepOn = true;
    lastBeepMs = millis();
    digitalWrite(PIN_BUZZ, HIGH);
  }
  if (beepOn && millis() - lastBeepMs > 120) {
    digitalWrite(PIN_BUZZ, LOW);
  }
}

void drawScreen() {
  lcd.setCursor(0, 0);
  if (!haveCalibration) {
    lcd.print("CAL NEEDED      ");
  } else {
    lcd.print(stable ? "STEADY          " : "weighing...     ");
  }
  lcd.setCursor(0, 1);
  if (typedGrams > 0) {
    lcd.print("known ");
    lcd.print(typedGrams);
    lcd.print(" g      ");
  } else {
    lcd.print(grams, 0);
    lcd.print(" g            ");
  }
}

void setup() {
  pinMode(PIN_BUZZ, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_BUZZ, LOW);
  digitalWrite(PIN_LED, LOW);

  lcd.init();
  lcd.backlight();
  lcd.print("Kitchen scale");

  scale.begin(PIN_DT, PIN_SCK);
  float factor = 0;
  if (loadCalibration(factor)) {
    scale.set_scale(factor);
    haveCalibration = true;
  }
  scale.tare(10);       // assumes the scale is empty at power-up
  delay(800);
  lcd.clear();
}

void loop() {
  char k = pad.getKey();
  if (k) handleKey(k);

  if (millis() - lastReadMs > 150) {
    lastReadMs = millis();
    readWeight();
    drawScreen();
  }
  updateOutputs();
}

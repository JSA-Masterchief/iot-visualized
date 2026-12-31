// Fine dust logger: Joy-IT HM3301 (I2C 0x40), LCD 16x2 (I2C 0x27), buzzer D12, LED D13, button D11.
#include <Wire.h>
#include <Seeed_HM330X.h>
#include <LiquidCrystal_I2C.h>

HM330X dust;
LiquidCrystal_I2C lcd(0x27, 16, 2);
uint8_t buf[30];

const int PIN_BUZZ = 12;
const int PIN_LED = 13;
const int PIN_BTN = 11;

const int ALERT_PM25 = 35;               // ug/m3 that sets off the buzzer and LED
const unsigned long WARMUP_MS = 30000UL;
const unsigned long READ_EVERY_MS = 2000UL;

int pm25 = 0;
int peakPm25 = 0;
bool showPeak = false;
bool lastBtn = HIGH;
unsigned long startMs = 0;
unsigned long lastReadMs = 0;
bool sensorOk = false;

// PM2.5 is the atmospheric value in bytes 12 and 13 of the frame.
bool readDust() {
  if (dust.read_sensor_value(buf, 29) != 0) return false;
  pm25 = (buf[12] << 8) | buf[13];
  if (pm25 > peakPm25) peakPm25 = pm25;
  return true;
}

void setup() {
  pinMode(PIN_BUZZ, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  pinMode(PIN_BTN, INPUT_PULLUP);
  digitalWrite(PIN_BUZZ, LOW);
  digitalWrite(PIN_LED, LOW);

  Serial.begin(9600);
  lcd.init();
  lcd.backlight();
  lcd.print("Dust logger");

  if (dust.init()) {
    lcd.setCursor(0, 1);
    lcd.print("HM3301 not found");
    Serial.println("HM3301 init failed. Check the wires.");
    while (true) {
    }
  }
  startMs = millis();
}

void checkButton() {
  bool now = digitalRead(PIN_BTN);
  if (lastBtn == HIGH && now == LOW) {
    showPeak = !showPeak;
  }
  lastBtn = now;
}

void showScreen() {
  lcd.setCursor(0, 0);
  if (millis() - startMs < WARMUP_MS) {
    lcd.print("WARMING UP...   ");
    lcd.setCursor(0, 1);
    lcd.print("please wait     ");
    return;
  }
  lcd.print("PM2.5 ");
  lcd.print(pm25);
  lcd.print(" ug/m3   ");
  lcd.setCursor(0, 1);
  if (showPeak) {
    lcd.print("PEAK ");
    lcd.print(peakPm25);
    lcd.print("          ");
  } else {
    lcd.print(pm25 >= ALERT_PM25 ? "ALERT: high dust " : "air is OK        ");
  }
}

void loop() {
  checkButton();

  if (millis() - lastReadMs >= READ_EVERY_MS) {
    lastReadMs = millis();
    sensorOk = readDust();
    if (sensorOk) {
      Serial.print("PM2.5 ");
      Serial.println(pm25);
    } else {
      Serial.println("read failed");
    }
  }

  bool warmed = millis() - startMs >= WARMUP_MS;
  bool alert = warmed && pm25 >= ALERT_PM25;
  digitalWrite(PIN_LED, alert ? HIGH : LOW);
  if (alert && (millis() / 500) % 2 == 0) {
    digitalWrite(PIN_BUZZ, HIGH);
  } else {
    digitalWrite(PIN_BUZZ, LOW);
  }

  showScreen();
  delay(100);
}

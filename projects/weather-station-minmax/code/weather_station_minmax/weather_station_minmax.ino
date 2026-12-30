// Weather station with min/max memory: SHT31 + BMP388 + DS1307. Today's min and max temperature are kept in EEPROM.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot
//         SHT31 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA           (address 0x44)
//         BMP388 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA          (address 0x77, CS and SDO empty)
//         DS1307 breakout 5V -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA  (address 0x68, CR1220 cell)
//         NEXT button leg 1a -> D6, RESET button leg 1a -> D7, diagonal legs 2b -> GND_1
// Libraries: "Adafruit SHT31 Library", "Adafruit BMP3XX Library", "RTClib", "LiquidCrystal"

#include <Wire.h>
#include <Adafruit_SHT31.h>
#include <Adafruit_BMP3XX.h>
#include <RTClib.h>
#include <LiquidCrystal.h>
#include <EEPROM.h>

struct Extremes {
  float tMin;
  float tMax;
  uint8_t maxHour;
  uint8_t maxMinute;
  uint8_t day;          // the day of month these values belong to
  uint8_t valid;        // 0xA5 when the record has been written
};

Adafruit_SHT31 sht = Adafruit_SHT31();
Adafruit_BMP3XX bmp;
RTC_DS1307 rtc;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

const int NEXT_BUTTON = 6;
const int RESET_BUTTON = 7;
const int EE_ADDR = 0;
Extremes ex;
int screen = 0;
float tC = 0.0;
float rh = 0.0;
float hPa = 0.0;
unsigned long lastSample = 0;

bool pressed(int pin) {
  if (digitalRead(pin) == LOW) {
    delay(30);
    if (digitalRead(pin) == LOW) {
      while (digitalRead(pin) == LOW) {}
      return true;
    }
  }
  return false;
}

void saveExtremes() {
  ex.valid = 0xA5;
  EEPROM.put(EE_ADDR, ex);
}

void startNewDay(float t, DateTime now) {
  ex.tMin = t;
  ex.tMax = t;
  ex.maxHour = now.hour();
  ex.maxMinute = now.minute();
  ex.day = now.day();
  saveExtremes();
}

void printTwo(int v) {
  if (v < 10) lcd.print('0');
  lcd.print(v);
}

void showScreen(DateTime now) {
  lcd.clear();
  lcd.setCursor(0, 0);
  if (screen == 0) {
    lcd.print(tC, 1);
    lcd.print(" C  ");
    lcd.print((int)rh);
    lcd.print(" %RH");
    lcd.setCursor(0, 1);
    lcd.print("now ");
    printTwo(now.hour());
    lcd.print(':');
    printTwo(now.minute());
  } else if (screen == 1) {
    lcd.print(hPa, 1);
    lcd.print(" hPa");
    lcd.setCursor(0, 1);
    lcd.print("date ");
    printTwo(now.day());
    lcd.print('/');
    printTwo(now.month());
  } else {
    lcd.print("min ");
    lcd.print(ex.tMin, 1);
    lcd.print(" max ");
    lcd.print(ex.tMax, 1);
    lcd.setCursor(0, 1);
    lcd.print("max at ");
    printTwo(ex.maxHour);
    lcd.print(':');
    printTwo(ex.maxMinute);
  }
}

void setup() {
  Serial.begin(9600);
  pinMode(NEXT_BUTTON, INPUT_PULLUP);
  pinMode(RESET_BUTTON, INPUT_PULLUP);
  lcd.begin(16, 2);
  if (!sht.begin(0x44) || !bmp.begin_I2C(0x77) || !rtc.begin()) {
    lcd.print("Sensor missing");
    while (true) {}
  }
  bmp.setPressureOversampling(BMP3_OVERSAMPLING_8X);
  bmp.setIIRFilterCoeff(BMP3_IIR_FILTER_COEFF_3);
  if (!rtc.isrunning()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  }
  EEPROM.get(EE_ADDR, ex);
  if (ex.valid != 0xA5) {
    ex.tMin = 0;
    ex.tMax = 0;
    ex.day = 0;
  }
  lcd.print("Weather station");
  delay(800);
}

void loop() {
  if (pressed(NEXT_BUTTON)) screen = (screen + 1) % 3;

  DateTime now = rtc.now();
  if (millis() - lastSample >= 5000 || lastSample == 0) {
    lastSample = millis();
    float t = sht.readTemperature();
    float h = sht.readHumidity();
    if (bmp.performReading()) hPa = bmp.pressure / 100.0;
    if (!isnan(t) && !isnan(h)) {
      tC = t;
      rh = h;
      if (ex.valid != 0xA5 || ex.day != now.day()) {
        startNewDay(tC, now);          // a new day (or first run) starts the record
      } else if (tC < ex.tMin) {
        ex.tMin = tC;
        saveExtremes();
      } else if (tC > ex.tMax) {
        ex.tMax = tC;
        ex.maxHour = now.hour();
        ex.maxMinute = now.minute();
        saveExtremes();
      }
    }
  }

  if (pressed(RESET_BUTTON)) {
    startNewDay(tC, now);
    Serial.println("min and max reset");
  }

  showScreen(now);
  Serial.print(now.timestamp());
  Serial.print("  T ");
  Serial.print(tC, 2);
  Serial.print("  min ");
  Serial.print(ex.tMin, 2);
  Serial.print("  max ");
  Serial.println(ex.tMax, 2);
  delay(500);
}

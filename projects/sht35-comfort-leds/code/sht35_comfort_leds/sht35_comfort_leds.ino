// Comfort meter: DFRobot SHT35 (I2C 0x44) and 16x2 LCD (I2C 0x27) on SDA/SCL.
// Green LED D12 = comfortable, red LED D13 = too humid or too warm.

#include <Wire.h>
#include <string.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

const int PIN_GREEN = 12;
const int PIN_RED = 13;
const uint8_t SHT_ADDR = 0x44;

const float T_LOW = 19.0, T_HIGH = 26.0;
const float H_LOW = 30.0, H_HIGH = 60.0;
const float H_TOO_HUMID = 65.0;
const float T_TOO_WARM = 28.0;

float tempC = 0;
float humidity = 0;
bool sensorOk = false;
unsigned long lastReadMs = 0;

// One high repeatability measurement (command 0x2C 0x06). Returns false if the sensor does not answer.
bool readSht() {
  Wire.beginTransmission(SHT_ADDR);
  Wire.write(0x2C);
  Wire.write(0x06);
  if (Wire.endTransmission() != 0) return false;
  delay(20);
  if (Wire.requestFrom((int)SHT_ADDR, 6) != 6) return false;
  uint8_t d[6];
  for (int i = 0; i < 6; i++) d[i] = Wire.read();
  uint16_t rawT = ((uint16_t)d[0] << 8) | d[1];
  uint16_t rawH = ((uint16_t)d[3] << 8) | d[4];
  tempC = -45.0 + 175.0 * rawT / 65535.0;
  humidity = 100.0 * rawH / 65535.0;
  return true;
}

const char *wordFor(float t, float h) {
  if (t > T_TOO_WARM) return "too warm";
  if (h > H_TOO_HUMID) return "too humid";
  if (t < T_LOW) return "chilly";
  if (h < H_LOW) return "too dry";
  if (t > T_HIGH) return "warm";
  if (h > H_HIGH) return "muggy";
  return "comfy";
}

void setup() {
  pinMode(PIN_GREEN, OUTPUT);
  pinMode(PIN_RED, OUTPUT);
  digitalWrite(PIN_GREEN, LOW);
  digitalWrite(PIN_RED, LOW);
  Serial.begin(9600);
  lcd.init();
  lcd.backlight();
  lcd.print("Comfort meter");
  delay(800);
  lcd.clear();
}

void loop() {
  if (millis() - lastReadMs > 2000) {
    lastReadMs = millis();
    sensorOk = readSht();
    if (sensorOk) {
      Serial.print("T ");
      Serial.print(tempC);
      Serial.print(" C  RH ");
      Serial.println(humidity);
    } else {
      Serial.println("SHT35 not answering at 0x44");
    }

    lcd.setCursor(0, 0);
    if (sensorOk) {
      lcd.print(tempC, 1);
      lcd.print(" C  ");
      lcd.print(humidity, 0);
      lcd.print(" %RH    ");
    } else {
      lcd.print("no sensor       ");
    }
    lcd.setCursor(0, 1);
    lcd.print(sensorOk ? wordFor(tempC, humidity) : "check wiring");
    lcd.print("                ");

    bool comfy = sensorOk && strcmp(wordFor(tempC, humidity), "comfy") == 0;
    bool bad = sensorOk && !comfy && (tempC > T_TOO_WARM || humidity > H_TOO_HUMID);
    digitalWrite(PIN_GREEN, comfy ? HIGH : LOW);
    digitalWrite(PIN_RED, bad ? HIGH : LOW);
  }
}

// Battery logger on a LOLIN D32.
// DS3231 (0x68), 24LC256 EEPROM (0x50) and BME280 (0x77) on the I2C bus:
// SDA GPIO21, SCL GPIO22. Button GPIO4 (to GND), status LED GPIO19.
// Each record is 10 bytes: y, mo, d, h, mi, temp x100 (int16), hum x100 (uint16), spare.

#include <Wire.h>
#include <Adafruit_BME280.h>

const uint8_t DS3231_ADDR = 0x68;
const uint8_t EEPROM_ADDR = 0x50;
const int BTN_PIN = 4;
const int LED_PIN = 19;
const unsigned long LOG_MS = 60000;      // one record a minute
const int MAX_RECORDS = 1000;
const int HEADER_BYTES = 16;             // address 0..1 holds the record count
const int REC_BYTES = 10;

struct DT { int y, mo, d, h, mi, s; };
struct Record { uint8_t y, mo, d, h, mi; int16_t t100; uint16_t h100; uint8_t spare; };

Adafruit_BME280 bme;
unsigned long lastLog = 0;
unsigned long pressStart = 0;
bool lastBtn = HIGH;

uint8_t bcd2dec(uint8_t b) { return (b >> 4) * 10 + (b & 0x0F); }
uint8_t dec2bcd(uint8_t d) { return ((d / 10) << 4) | (d % 10); }

bool readRtc(DT &t) {
  Wire.beginTransmission(DS3231_ADDR);
  Wire.write(0x00);
  if (Wire.endTransmission() != 0) return false;
  if (Wire.requestFrom(DS3231_ADDR, (uint8_t)7) != 7) return false;
  t.s = bcd2dec(Wire.read() & 0x7F);
  t.mi = bcd2dec(Wire.read());
  t.h = bcd2dec(Wire.read() & 0x3F);
  Wire.read();
  t.d = bcd2dec(Wire.read());
  t.mo = bcd2dec(Wire.read() & 0x1F);
  t.y = 2000 + bcd2dec(Wire.read());
  return true;
}

void writeRtc(const DT &t) {
  Wire.beginTransmission(DS3231_ADDR);
  Wire.write(0x00);
  Wire.write(dec2bcd(t.s));
  Wire.write(dec2bcd(t.mi));
  Wire.write(dec2bcd(t.h));
  Wire.write(dec2bcd(1));
  Wire.write(dec2bcd(t.d));
  Wire.write(dec2bcd(t.mo));
  Wire.write(dec2bcd(t.y - 2000));
  Wire.endTransmission();
}

DT compileTime() {
  const char *months = "JanFebMarAprMayJunJulAugSepOctNovDec";
  char m[4];
  int d = 1, y = 2026, h = 0, mi = 0, s = 0;
  sscanf(__DATE__, "%3s %d %d", m, &d, &y);
  sscanf(__TIME__, "%d:%d:%d", &h, &mi, &s);
  int mo = (strstr(months, m) - months) / 3 + 1;
  DT t = {y, mo, d, h, mi, s};
  return t;
}

void eepromWriteByte(uint16_t addr, uint8_t v) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(addr >> 8);
  Wire.write(addr & 0xFF);
  Wire.write(v);
  Wire.endTransmission();
  delay(6);                               // internal write cycle, about 5 ms
}

uint8_t eepromReadByte(uint16_t addr) {
  Wire.beginTransmission(EEPROM_ADDR);
  Wire.write(addr >> 8);
  Wire.write(addr & 0xFF);
  Wire.endTransmission();
  Wire.requestFrom(EEPROM_ADDR, (uint8_t)1);
  return Wire.available() ? Wire.read() : 0;
}

uint16_t recordCount() {
  return eepromReadByte(0) << 8 | eepromReadByte(1);
}

void setRecordCount(uint16_t n) {
  eepromWriteByte(0, n >> 8);
  eepromWriteByte(1, n & 0xFF);
}

void writeRecord(uint16_t index, const Record &r) {
  uint16_t base = HEADER_BYTES + index * REC_BYTES;
  const uint8_t *p = (const uint8_t *)&r;
  for (int i = 0; i < REC_BYTES; i++) eepromWriteByte(base + i, p[i]);
}

Record readRecord(uint16_t index) {
  Record r;
  uint8_t *p = (uint8_t *)&r;
  uint16_t base = HEADER_BYTES + index * REC_BYTES;
  for (int i = 0; i < REC_BYTES; i++) p[i] = eepromReadByte(base + i);
  return r;
}

void logNow() {
  DT t;
  if (!readRtc(t)) {
    Serial.println("RTC not found");
    return;
  }
  Record r;
  r.y = t.y - 2000; r.mo = t.mo; r.d = t.d; r.h = t.h; r.mi = t.mi;
  r.t100 = (int16_t)(bme.readTemperature() * 100);
  r.h100 = (uint16_t)(bme.readHumidity() * 100);
  r.spare = 0;

  uint16_t n = recordCount();
  writeRecord(n % MAX_RECORDS, r);
  setRecordCount(n + 1);

  digitalWrite(LED_PIN, HIGH);
  Serial.printf("logged #%u 20%02d-%02d-%02d %02d:%02d  %.2f C  %.2f %%RH\n",
                n + 1, r.y, r.mo, r.d, r.h, r.mi, r.t100 / 100.0, r.h100 / 100.0);
  delay(150);
  digitalWrite(LED_PIN, LOW);
}

void dumpAll() {
  uint16_t n = recordCount();
  uint16_t count = n < MAX_RECORDS ? n : MAX_RECORDS;
  Serial.printf("--- %u records stored (total logged %u) ---\n", count, n);
  for (uint16_t i = 0; i < count; i++) {
    Record r = readRecord(i);
    Serial.printf("%02d-%02d-%02d %02d:%02d  %.2f C  %.2f %%RH\n",
                  r.y, r.mo, r.d, r.h, r.mi, r.t100 / 100.0, r.h100 / 100.0);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  Wire.begin(21, 22);
  if (!bme.begin(0x77)) Serial.println("BME280 not found");

  if (digitalRead(BTN_PIN) == LOW) {    // held at boot: set the clock
    writeRtc(compileTime());
    Serial.println("Clock set to compile time");
  }
  Serial.println("Logger ready. Press the button to dump the log.");
}

void loop() {
  if (millis() - lastLog >= LOG_MS || lastLog == 0) {
    lastLog = millis();
    logNow();
  }

  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) pressStart = millis();
  if (lastBtn == LOW && b == HIGH) {
    unsigned long held = millis() - pressStart;
    if (held >= 2000) {
      setRecordCount(0);
      Serial.println("CLEARED");
    } else if (held > 30) {
      dumpAll();
    }
  }
  lastBtn = b;
  delay(20);
}

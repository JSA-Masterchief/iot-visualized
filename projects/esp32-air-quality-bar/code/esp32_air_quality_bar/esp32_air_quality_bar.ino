// Air quality bar graph and alarm on an ESP32 DevKitC.
// SGP30 (eCO2 and TVOC), SHT31 (temperature and humidity), 24-bar bar graph,
// all on the I2C bus: SDA GPIO21, SCL GPIO22. Buzzer on GPIO13, LED on GPIO14.

#include <Wire.h>
#include <Adafruit_SGP30.h>
#include <Adafruit_SHT31.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

const int BUZZ_PIN = 13;
const int LED_PIN = 14;
const int BAD_PPM = 1500;     // eCO2 above this counts as bad air
const int BAD_NEEDED = 3;     // this many bad readings in a row sound the alarm

Adafruit_SGP30 sgp;
Adafruit_SHT31 sht;
Adafruit_24bargraph bar;
int badCount = 0;
unsigned long lastRead = 0;
int warmupReadings = 0;

void drawBar(int eco2) {
  int lit = constrain(map(eco2, 400, 2000, 0, 24), 0, 24);
  for (int i = 0; i < 24; i++) {
    uint8_t color;
    if (i >= 16) color = LED_RED;
    else if (i >= 8) color = LED_YELLOW;
    else color = LED_GREEN;
    bar.setBar(i, i < lit ? color : LED_OFF);
  }
  bar.writeDisplay();
}

void alarm(bool on) {
  digitalWrite(LED_PIN, on ? HIGH : LOW);
  if (on) ledcWriteTone(BUZZ_PIN, 2200);
  else ledcWriteTone(BUZZ_PIN, 0);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(BUZZ_PIN, 2000, 8);
  ledcWriteTone(BUZZ_PIN, 0);

  Wire.begin(21, 22);
  if (!sgp.begin()) Serial.println("SGP30 not found");
  if (!sht.begin(0x44)) Serial.println("SHT31 not found at 0x44");
  bar.begin(0x70);
  bar.clear();
  bar.writeDisplay();
}

void loop() {
  if (millis() - lastRead < 1000) return;
  lastRead = millis();

  float tC = sht.readTemperature();
  float rh = sht.readHumidity();
  if (isnan(tC) || isnan(rh)) {
    Serial.println("SHT31 read failed");
  }

  if (!sgp.IAQmeasure()) {
    Serial.println("SGP30 read failed");
    return;
  }
  int eco2 = sgp.eCO2;
  int tvoc = sgp.TVOC;

  if (warmupReadings < 15) {
    warmupReadings++;
    Serial.print("Warming up ");
    Serial.print(warmupReadings);
    Serial.println("/15");
  }
  drawBar(eco2);

  if (eco2 > BAD_PPM) badCount++;
  else badCount = 0;
  alarm(badCount >= BAD_NEEDED);

  Serial.print("eCO2=");
  Serial.print(eco2);
  Serial.print(" ppm  TVOC=");
  Serial.print(tvoc);
  Serial.print(" ppb  T=");
  Serial.print(tC, 1);
  Serial.print(" C  RH=");
  Serial.print(rh, 0);
  Serial.println(" %");
}

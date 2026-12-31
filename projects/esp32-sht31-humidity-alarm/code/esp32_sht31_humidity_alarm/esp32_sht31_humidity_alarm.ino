// Humidity alarm on a LOLIN D32 with an SHT31 sensor.
// SHT31 on the I2C bus (SDA GPIO21, SCL GPIO22), address 0x44.
// Buzzer on GPIO25 (passive), LED on GPIO26.

#include <Wire.h>
#include <Adafruit_SHT31.h>

const int BUZZ_PIN = 25;
const int LED_PIN = 26;
const float HUMID_LIMIT = 70.0;   // percent relative humidity
const float CLEAR_MARGIN = 5.0;   // alarm clears at limit minus this
const int CONFIRM_READINGS = 10;  // readings in a row above the limit

Adafruit_SHT31 sht;
int highCount = 0;
bool alarmOn = false;

void setAlarm(bool on) {
  alarmOn = on;
  digitalWrite(LED_PIN, on ? HIGH : LOW);
  if (on) ledcWriteTone(BUZZ_PIN, 2000);
  else ledcWriteTone(BUZZ_PIN, 0);
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(BUZZ_PIN, 2000, 8);
  ledcWriteTone(BUZZ_PIN, 0);

  Wire.begin(21, 22);
  if (!sht.begin(0x44)) {
    Serial.println("SHT31 not found at 0x44");
    while (true) delay(1000);
  }
}

void loop() {
  float t = sht.readTemperature();
  float rh = sht.readHumidity();

  if (isnan(rh) || isnan(t)) {
    Serial.println("read failed");
    delay(2000);
    return;
  }

  if (rh > HUMID_LIMIT) {
    if (highCount < CONFIRM_READINGS) highCount++;
  } else {
    highCount = 0;
  }
  if (!alarmOn && highCount >= CONFIRM_READINGS) setAlarm(true);
  if (alarmOn && rh < HUMID_LIMIT - CLEAR_MARGIN) setAlarm(false);

  Serial.print("T=");
  Serial.print(t, 1);
  Serial.print(" C  RH=");
  Serial.print(rh, 1);
  Serial.print(" %  high-count=");
  Serial.print(highCount);
  Serial.print(alarm ? "  ALARM" : "");
  Serial.println();
  delay(2000);
}

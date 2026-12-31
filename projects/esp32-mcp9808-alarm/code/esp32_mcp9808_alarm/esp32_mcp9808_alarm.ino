// Temperature alarm on a DFRobot FireBeetle ESP32 with an MCP9808.
// MCP9808 on the I2C bus (SDA GPIO21, SCL GPIO22), address 0x18.
// Buzzer on D2 (GPIO25), LED on D3 (GPIO26).

#include <Wire.h>
#include <Adafruit_MCP9808.h>

const int BUZZ_PIN = 25;
const int LED_PIN = 26;
const float LIMIT_C = 28.0;
const float HYST_C = 1.0;

Adafruit_MCP9808 sensor;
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
  if (!sensor.begin(0x18)) {
    Serial.println("MCP9808 not found. Check SDA, SCL, 3V3 and GND.");
    while (true) delay(1000);
  }
}

void loop() {
  float t = sensor.readTempC();
  Serial.print("temperature: ");
  Serial.print(t, 2);
  Serial.println(" C");

  if (!alarmOn && t > LIMIT_C) setAlarm(true);
  if (alarmOn && t < LIMIT_C - HYST_C) setAlarm(false);
  delay(1000);
}

// Heat alarm on the Pico. MCP9808 at address 0x18 on I2C0 (SDA GP4, SCL GP5).
// Buzzer on GP15, warning LED on GP16. Hysteresis: alarm above 28 C, clear below 26 C.
#include <Wire.h>
#include <Adafruit_MCP9808.h>

const int BUZZER_PIN = 15;
const int LED_PIN = 16;
const float ALARM_C = 28.0;
const float CLEAR_C = 26.0;

Adafruit_MCP9808 sensor;
bool alarm = false;

void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(LED_PIN, LOW);

  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!sensor.begin(0x18)) {
    Serial.println("No MCP9808 at 0x18. Check GP4, GP5, 3V3 and GND.");
    while (true) delay(1000);
  }
  sensor.setResolution(2);     // 0.0625 C steps, about 0.25 s per reading
}

void loop() {
  float c = sensor.readTempC();
  if (!alarm && c > ALARM_C) alarm = true;
  if (alarm && c < CLEAR_C) alarm = false;

  digitalWrite(LED_PIN, alarm ? HIGH : LOW);
  if (alarm) {
    tone(BUZZER_PIN, 2000, 200);   // a passive buzzer needs a tone, not a plain HIGH
  } else {
    noTone(BUZZER_PIN);
  }

  Serial.print(c, 2);
  Serial.println(alarm ? " C  ALARM" : " C");
  delay(1000);
}

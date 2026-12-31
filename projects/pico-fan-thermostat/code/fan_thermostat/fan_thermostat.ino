// Fan thermostat on the Pico. BME280 on I2C0 (SDA GP4, SCL GP5). Setpoint knob on
// ADC0 (GP26) maps to 18 to 32 C. Relay on GP14 runs the fan, LED on GP15 shows it.
#include <Wire.h>
#include <Adafruit_BME280.h>

const int KNOB_PIN = 26;
const int RELAY_PIN = 14;
const int RUN_LED = 15;
const float MIN_SET = 18.0;
const float MAX_SET = 32.0;
const float DEAD_BAND = 0.5;   // fan turns on above setpoint + band, off below setpoint - band

Adafruit_BME280 bme;
bool fanOn = false;

float setpoint() {
  int raw = analogRead(KNOB_PIN);            // 0 to 4095 with 12-bit reads
  return MIN_SET + (MAX_SET - MIN_SET) * raw / 4095.0;
}

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(RUN_LED, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);
  digitalWrite(RUN_LED, LOW);
  analogReadResolution(12);

  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!bme.begin(0x76) && !bme.begin(0x77)) {
    Serial.println("No BME280 found. Check GP4, GP5, 3V3 and GND.");
    while (true) delay(1000);
  }
}

void loop() {
  float room = bme.readTemperature();
  float target = setpoint();

  if (!fanOn && room > target + DEAD_BAND) fanOn = true;
  if (fanOn && room < target - DEAD_BAND) fanOn = false;

  digitalWrite(RELAY_PIN, fanOn ? HIGH : LOW);
  digitalWrite(RUN_LED, fanOn ? HIGH : LOW);

  Serial.print("room ");
  Serial.print(room, 1);
  Serial.print(" C  target ");
  Serial.print(target, 1);
  Serial.println(fanOn ? " C  fan ON" : " C  fan off");
  delay(1000);
}

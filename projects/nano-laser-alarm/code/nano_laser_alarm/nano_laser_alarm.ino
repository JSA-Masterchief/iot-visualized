// Laser distance alarm: a VL53L0X measures the distance; a Grove buzzer sounds under 300 mm.
// Wiring: VL53L0X VIN -> 5V, GND -> GND_1, SCL -> A5, SDA -> A4 (the Nano's I2C pins)
//         Grove buzzer VCC -> 5V, GND -> GND_2, SIG -> D6
// Libraries: "Adafruit_VL53L0X"

#include <Wire.h>
#include <Adafruit_VL53L0X.h>

Adafruit_VL53L0X laser = Adafruit_VL53L0X();
const int BUZZER_PIN = 6;
const int ALARM_MM = 300;

void setup() {
  Serial.begin(9600);
  pinMode(BUZZER_PIN, OUTPUT);
  if (!laser.begin()) {
    Serial.println("VL53L0X not found: check A4, A5, 5V and GND");
    while (true) {}
  }
}

void loop() {
  VL53L0X_RangingMeasurementData_t m;
  laser.rangingTest(&m, false);
  if (m.RangeStatus != 4) {                  // 4 means out of range
    Serial.println(m.RangeMilliMeter);
    if (m.RangeMilliMeter < ALARM_MM) tone(BUZZER_PIN, 2300);
    else noTone(BUZZER_PIN);
  } else {
    Serial.println("out of range");
    noTone(BUZZER_PIN);
  }
  delay(100);
}

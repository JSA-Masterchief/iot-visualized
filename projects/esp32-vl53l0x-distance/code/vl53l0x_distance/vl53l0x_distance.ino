// VL53L0X laser distance on the ESP32's I2C bus. The LED on GPIO33 lights under 200 mm.
// Wiring: VL53L0X VIN to 3V3, GND to GND, SCL to GPIO22, SDA to GPIO21.
//         LED anode to GPIO33 through 220 Ohm, cathode to GND.
#include <Wire.h>
#include <Adafruit_VL53L0X.h>

Adafruit_VL53L0X lox;
const int LED_PIN = 33;
const int NEAR_MM = 200;

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  pinMode(LED_PIN, OUTPUT);

  if (!lox.begin()) {
    Serial.println("No VL53L0X found. Check SDA 21, SCL 22, 3V3 and GND.");
    while (true) delay(1000);
  }
  Serial.println("VL53L0X ready.");
}

void loop() {
  VL53L0X_RangingMeasurementData_t m;
  lox.rangingTest(&m, false);

  if (m.RangeStatus != 4) {               // status 4 means out of range
    Serial.print("Distance: ");
    Serial.print(m.RangeMilliMeter);
    Serial.println(" mm");
    digitalWrite(LED_PIN, m.RangeMilliMeter < NEAR_MM ? HIGH : LOW);
  } else {
    Serial.println("Out of range");
    digitalWrite(LED_PIN, LOW);
  }

  delay(100);
}

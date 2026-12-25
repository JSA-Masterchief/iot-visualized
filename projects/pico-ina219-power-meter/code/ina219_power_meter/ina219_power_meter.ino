// INA219 power meter on the Pico's I2C0 bus (SDA GP4, SCL GP5).
// The meter sits between 3V3 and the load: VIN+ on the supply side, VIN- on the load side.
// Wiring: VIN and VIN+ to 3V3, GND to GND, SCL to GP5, SDA to GP4.
#include <Wire.h>
#include <Adafruit_INA219.h>

Adafruit_INA219 ina219;   // address 0x40

void setup() {
  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();

  if (!ina219.begin()) {
    Serial.println("No INA219 found. Check GP4 (SDA), GP5 (SCL), 3V3 and GND.");
    while (true) delay(1000);
  }
  ina219.setCalibration_16V_400mA();   // finer current steps for small loads
}

void loop() {
  float busV = ina219.getBusVoltage_V();
  float mA = ina219.getCurrent_mA();
  float mW = ina219.getPower_mW();

  Serial.print("bus ");
  Serial.print(busV, 2);
  Serial.print(" V   current ");
  Serial.print(mA, 1);
  Serial.print(" mA   power ");
  Serial.print(mW, 1);
  Serial.println(" mW");

  delay(500);
}

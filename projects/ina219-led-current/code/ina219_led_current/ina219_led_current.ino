// LED current meter: the INA219 sits in series with the LED's supply and reports the current and bus voltage.
// Wiring: INA219 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (I2C address 0x40)
//         VIN+ (VINP) -> 5V; VIN- (VINM) -> LED anode through 220 Ohm; LED cathode -> GND_1
//         LCD: RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW to GND, VSS GND_1, VDD 5V, A through 220 Ohm to 5V
// Libraries: "Adafruit INA219", "LiquidCrystal"

#include <Wire.h>
#include <Adafruit_INA219.h>
#include <LiquidCrystal.h>

Adafruit_INA219 ina;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

void setup() {
  Serial.begin(9600);
  lcd.begin(16, 2);
  if (!ina.begin()) {
    lcd.print("No INA219");
    while (true) {}
  }
  ina.setCalibration_32V_2A();          // up to 32 V and 2 A
  lcd.print("LED current");
  delay(800);
}

void loop() {
  float mA = ina.getCurrent_mA();
  float busV = ina.getBusVoltage_V();

  lcd.clear();
  lcd.print(mA, 1);
  lcd.print(" mA");
  lcd.setCursor(0, 1);
  lcd.print(busV, 2);
  lcd.print(" V supply");

  Serial.print(mA, 1);
  Serial.print(" mA, ");
  Serial.print(busV, 2);
  Serial.println(" V");
  delay(500);
}

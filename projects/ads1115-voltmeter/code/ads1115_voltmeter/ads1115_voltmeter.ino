// 16-bit voltmeter: an ADS1115 reads the pot's wiper voltage on its A0 input; the LCD shows volts.
// Wiring: ADS1115 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (ADDR empty, address 0x48)
//         pot CCW -> GND_1, CW -> 5V, WIPER -> ADS1115 A0
//         LCD: RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW to GND, VSS GND_1, VDD 5V, A through 220 Ohm to 5V
// Libraries: "Adafruit ADS1X15", "LiquidCrystal"

#include <Wire.h>
#include <Adafruit_ADS1X15.h>
#include <LiquidCrystal.h>

Adafruit_ADS1115 ads;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

void setup() {
  Serial.begin(9600);
  lcd.begin(16, 2);
  if (!ads.begin(0x48)) {
    lcd.print("No ADS1115");
    while (true) {}
  }
  ads.setGain(GAIN_TWOTHIRDS);          // range plus or minus 6.144 V; the input stays below 5 V here
  lcd.print("Voltmeter");
  delay(800);
}

void loop() {
  int16_t raw = ads.readADC_SingleEnded(0);
  float volts = ads.computeVolts(raw);

  lcd.clear();
  lcd.print(volts, 3);
  lcd.print(" V");
  lcd.setCursor(0, 1);
  lcd.print("raw ");
  lcd.print(raw);

  Serial.print(raw);
  Serial.print(" counts, ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(300);
}

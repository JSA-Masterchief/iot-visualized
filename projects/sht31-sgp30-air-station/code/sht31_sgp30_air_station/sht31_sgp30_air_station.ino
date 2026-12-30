// Two-sensor air station: an SHT31 (0x44) and an SGP30 (0x58) share one I2C bus; the LCD shows both.
// Wiring: SHT31 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA
//         SGP30 VCC -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL
//         LCD: RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW to GND, VSS GND_1, VDD 5V, A through 220 Ohm to 5V
// Libraries: "Adafruit SHT31 Library", "Adafruit SGP30 Sensor", "LiquidCrystal"

#include <Wire.h>
#include <Adafruit_SHT31.h>
#include <Adafruit_SGP30.h>
#include <LiquidCrystal.h>

Adafruit_SHT31 sht = Adafruit_SHT31();
Adafruit_SGP30 sgp;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

unsigned long lastScreen = 0;
int screen = 0;
float tC = 0.0;
float rh = 0.0;

void setup() {
  Serial.begin(9600);
  lcd.begin(16, 2);
  if (!sht.begin(0x44) || !sgp.begin()) {
    lcd.print("Sensor missing");
    while (true) {}
  }
  sgp.IAQinit();
  lcd.print("Warming up...");
}

void loop() {
  sgp.IAQmeasure();                       // once a second, as the SGP30 requires

  if (millis() - lastScreen > 2000) {     // refresh the screen every 2 seconds
    lastScreen = millis();
    tC = sht.readTemperature();
    rh = sht.readHumidity();
    lcd.clear();
    lcd.setCursor(0, 0);
    if (screen == 0) {
      lcd.print(tC, 1);
      lcd.print(" C  ");
      lcd.print(rh, 0);
      lcd.print(" %RH");
      lcd.setCursor(0, 1);
      lcd.print("temp and humid");
    } else {
      lcd.print("TVOC ");
      lcd.print(sgp.TVOC);
      lcd.print(" ppb");
      lcd.setCursor(0, 1);
      lcd.print("eCO2 ");
      lcd.print(sgp.eCO2);
      lcd.print(" ppm");
    }
    screen = 1 - screen;
    Serial.print(tC, 1);
    Serial.print(" C, ");
    Serial.print(rh, 1);
    Serial.print(" %, TVOC ");
    Serial.println(sgp.TVOC);
  }
  delay(1000);
}

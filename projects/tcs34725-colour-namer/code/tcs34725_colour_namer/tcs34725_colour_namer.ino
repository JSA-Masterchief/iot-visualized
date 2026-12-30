// Colour namer: a TCS34725 looks at a card and the LCD names the colour it sees.
// Wiring: TCS34725 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA
//         LCD: RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW to GND, VSS GND_1, VDD 5V, A through 220 Ohm to 5V
// Libraries: "Adafruit TCS34725", "LiquidCrystal"

#include <Wire.h>
#include <Adafruit_TCS34725.h>
#include <LiquidCrystal.h>

Adafruit_TCS34725 tcs = Adafruit_TCS34725(TCS34725_INTEGRATIONTIME_50MS, TCS34725_GAIN_4X);
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

void setup() {
  Serial.begin(9600);
  lcd.begin(16, 2);
  if (!tcs.begin()) {
    lcd.print("No TCS34725");
    while (true) {}
  }
  lcd.print("Show a colour");
}

void loop() {
  uint16_t r, g, b, c;
  tcs.getRawData(&r, &g, &b, &c);

  const char* name = "white";
  if (c < 60) {
    name = "too dark";
  } else {
    uint16_t top = max(r, max(g, b));
    uint16_t low = min(r, min(g, b));
    if (top - low < top / 4) {
      name = "white/grey";             // channels are close together
    } else if (r == top) {
      name = "red";
    } else if (g == top) {
      name = "green";
    } else {
      name = "blue";
    }
  }

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print(name);
  lcd.setCursor(0, 1);
  lcd.print("clear ");
  lcd.print(c);

  Serial.print(name);
  Serial.print(" R");
  Serial.print(r);
  Serial.print(" G");
  Serial.print(g);
  Serial.print(" B");
  Serial.print(b);
  Serial.print(" C");
  Serial.println(c);
  delay(500);
}

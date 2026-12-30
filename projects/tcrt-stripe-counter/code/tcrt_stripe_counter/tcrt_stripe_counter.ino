// Stripe counter: counts dark stripes passing a reflective sensor on a white belt.
// Wiring: IR LED anode -> 220 Ohm -> 5V, cathode -> GND_1
//         phototransistor collector -> A0, and -> 5V through 10 kOhm; emitter -> GND_2
//         LCD + contrast pot as in the squeeze meter project
// Library: LiquidCrystal

#include <LiquidCrystal.h>

const int SENSE = A0;
const int DARK_AT = 600;        // example threshold: set it between your white and black readings
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);
int stripes = 0;
bool onDark = false;

void setup() {
  lcd.begin(16, 2);
  lcd.print("Stripes: 0");
  Serial.begin(9600);
}

void loop() {
  int v = analogRead(SENSE);
  bool dark = v > DARK_AT;
  if (dark && !onDark) {        // the edge of a new dark stripe
    stripes++;
    lcd.setCursor(0, 0);
    lcd.print("Stripes: ");
    lcd.print(stripes);
    lcd.print("   ");
  }
  onDark = dark;

  lcd.setCursor(0, 1);
  lcd.print("reading ");
  lcd.print(v);
  lcd.print("   ");
  Serial.println(v);
  delay(5);
}

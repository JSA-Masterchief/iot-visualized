// Show text on the SBC-LCD16x2 (I2C backpack, HD44780). Joy-IT's example uses the LiquidCrystal_I2C library.
// The backpack answers at 0x27 or 0x3F depending on its jumpers (Joy-IT manual): change the address if nothing shows.
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

void setup() {
  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0);
  lcd.print("joy-IT");
  lcd.setCursor(0, 1);
  lcd.print("I2C Serial LCD");
}

void loop() {
}

// Fade the LCD backlight on the RP2040-LCD-0.96 up and down, without a display library.
// The core variant file (arduino-pico 6.5.0, variants/waveshare_rp2040_lcd_0_96/pins_arduino.h) defines
// PIN_LCD_BL as GP25, matching the pinout drawing ("LCD_BL").
// The LCD controller is an ST7735S (the wiki links its datasheet); this sketch does not talk to it.

void setup() {
  Serial.begin(115200);
  analogWriteRange(255);
  Serial.println("Backlight fade on GP25 (LCD_BL)");
}

void loop() {
  for (int level = 0; level <= 255; level += 5) {
    analogWrite(PIN_LCD_BL, level);
    delay(20);
  }
  for (int level = 255; level >= 0; level -= 5) {
    analogWrite(PIN_LCD_BL, level);
    delay(20);
  }
}

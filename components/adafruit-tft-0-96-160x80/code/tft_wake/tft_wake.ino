// Reset and wake a 0.96 inch 160x80 ST7735 TFT, then turn its backlight to half brightness.
// This sketch sends three display commands over hardware SPI and draws nothing.
// Wiring: Vin -> 5V, GND -> GND, TFTCS -> D10, RST -> D9, DC -> D8, MOSI -> D11, SCK -> D13, LIT -> D6.
// The Vin pin takes 3 to 5 V. The guide says the SPI pins use 3 to 5 V logic, so the Uno can drive them directly.

#include <SPI.h>

const int TFT_CS = 10;
const int TFT_DC = 8;
const int TFT_RST = 9;
const int TFT_LITE = 6;

void tftCommand(uint8_t c) {
  digitalWrite(TFT_DC, LOW);
  digitalWrite(TFT_CS, LOW);
  SPI.transfer(c);
  digitalWrite(TFT_CS, HIGH);
}

void setup() {
  pinMode(TFT_CS, OUTPUT);
  digitalWrite(TFT_CS, HIGH);
  pinMode(TFT_DC, OUTPUT);
  pinMode(TFT_RST, OUTPUT);
  pinMode(TFT_LITE, OUTPUT);
  SPI.begin();

  // Hardware reset: the guide says the RST pin resets the TFT when pulled low.
  digitalWrite(TFT_RST, HIGH);
  delay(10);
  digitalWrite(TFT_RST, LOW);
  delay(10);
  digitalWrite(TFT_RST, HIGH);
  delay(120);

  tftCommand(0x01);   // SWRESET: software reset
  delay(150);
  tftCommand(0x11);   // SLPOUT: leave sleep mode
  delay(500);
  tftCommand(0x29);   // DISPON: display on

  analogWrite(TFT_LITE, 128);   // the Lite pin takes PWM for the backlight
}

void loop() {
}

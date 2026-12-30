// Humidity face: a smiling face on a red 8x8 matrix when humidity is 30 to 60 %, a frown otherwise.
// Wiring: SHT31 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA
//         Grove red LED matrix (HT16K33) VCC -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL (address 0x70)
// Libraries: "Adafruit SHT31 Library", "Adafruit LED Backpack Library", "Adafruit GFX Library"

#include <Wire.h>
#include <Adafruit_SHT31.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

Adafruit_SHT31 sht = Adafruit_SHT31();
Adafruit_8x8matrix matrix = Adafruit_8x8matrix();

// Draw a face: eyes at the top, then a smile (comfortable) or a frown.
void drawFace(bool smile) {
  matrix.clear();
  matrix.drawPixel(2, 2, LED_ON);     // left eye
  matrix.drawPixel(5, 2, LED_ON);     // right eye
  if (smile) {
    matrix.drawPixel(1, 5, LED_ON);
    matrix.drawPixel(2, 6, LED_ON);
    matrix.drawPixel(3, 6, LED_ON);
    matrix.drawPixel(4, 6, LED_ON);
    matrix.drawPixel(5, 6, LED_ON);
    matrix.drawPixel(6, 5, LED_ON);
  } else {
    matrix.drawPixel(1, 6, LED_ON);
    matrix.drawPixel(2, 5, LED_ON);
    matrix.drawPixel(3, 5, LED_ON);
    matrix.drawPixel(4, 5, LED_ON);
    matrix.drawPixel(5, 5, LED_ON);
    matrix.drawPixel(6, 6, LED_ON);
  }
  matrix.writeDisplay();
}

void setup() {
  Serial.begin(9600);
  matrix.begin(0x70);
  matrix.setRotation(0);
  if (!sht.begin(0x44)) {
    Serial.println("SHT31 not found: check wiring");
    while (true) {}
  }
}

void loop() {
  float rh = sht.readHumidity();
  if (isnan(rh)) {
    Serial.println("read failed");
    delay(2000);
    return;
  }
  bool comfortable = rh >= 30.0 && rh <= 60.0;
  drawFace(comfortable);

  Serial.print(rh, 1);
  Serial.println(comfortable ? " %RH  smile" : " %RH  frown");
  delay(2000);
}

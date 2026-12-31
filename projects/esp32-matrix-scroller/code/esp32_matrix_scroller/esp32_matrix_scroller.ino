// LED matrix scroller on an Adafruit ESP32 Feather V2.
// Bi-colour 8 x 8 backpack at I2C 0x70 (feather SCL and SDA).
// Button on GPIO14 (to GND) changes the colour and the speed.

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

const int BTN_PIN = 14;
const char *MESSAGE = "HELLO FROM ESP32  ";
const uint8_t COLOURS[3] = {LED_GREEN, LED_RED, LED_YELLOW};
const int DELAYS[3] = {90, 60, 130};

Adafruit_BicolorMatrix matrix = Adafruit_BicolorMatrix();
int mode = 0;
bool lastBtn = HIGH;
int x = 8;

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  Wire.begin();
  matrix.begin(0x70);
  matrix.setTextWrap(false);
  matrix.setTextSize(1);
  matrix.setBrightness(6);
}

void loop() {
  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) {
    mode = (mode + 1) % 3;
    delay(30);
  }
  lastBtn = b;

  int textWidth = strlen(MESSAGE) * 6;
  matrix.clear();
  matrix.setTextColor(COLOURS[mode]);
  matrix.setCursor(x, 0);
  matrix.print(MESSAGE);
  matrix.writeDisplay();

  x--;
  if (x < -textWidth) x = 8;
  Serial.printf("x=%d mode=%d\n", x, mode);
  delay(DELAYS[mode]);
}

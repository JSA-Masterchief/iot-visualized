// Scrolling message on a bi-colour 8x8 matrix backpack (HT16K33, 0x70) on I2C0
// (SDA GP4, SCL GP5). Button on GP14 cycles the colour: green, red, amber.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

const int BUTTON_PIN = 14;
const char* MESSAGE = "HELLO PICO";
const int SPEED_MS = 90;
const uint16_t COLOURS[3] = {LED_GREEN, LED_RED, LED_YELLOW};

Adafruit_BicolorMatrix matrix = Adafruit_BicolorMatrix();
int colour = 0;
bool lastButton = HIGH;
int x = 8;   // start off the right edge

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  matrix.begin(0x70);
  matrix.setTextWrap(false);
  matrix.setTextSize(1);
  matrix.setBrightness(6);
}

void loop() {
  bool b = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && b == LOW) {
    colour = (colour + 1) % 3;
    delay(30);
  }
  lastButton = b;

  matrix.clearDisplay();
  matrix.setTextColor(COLOURS[colour]);
  matrix.setCursor(x, 0);
  matrix.print(MESSAGE);
  matrix.writeDisplay();

  x--;
  int textWidth = (int)strlen(MESSAGE) * 6;   // 5 px glyph and 1 px gap
  if (x < -textWidth) x = 8;
  delay(SPEED_MS);
}

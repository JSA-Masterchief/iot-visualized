// Hot surface guard: MLX90614 (I2C 0x5A) and SSD1306 OLED (0x3C) on GPIO21 SDA / GPIO22 SCL.
// Buzzer GPIO25, LED GPIO27, unit button GPIO26 to GND.

#include <Wire.h>
#include <Adafruit_MLX90614.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

Adafruit_MLX90614 mlx = Adafruit_MLX90614();
Adafruit_SSD1306 display(128, 64, &Wire, -1);

const int PIN_BUZZ = 25;
const int PIN_LED_HOT = 27;
const int PIN_UNIT = 26;

const float HOT_C = 80.0;       // alarm above this object temperature
const float CLEAR_C = 75.0;     // alarm clears below this (hysteresis)

bool fahrenheit = false;
bool hot = false;
bool lastUnit = HIGH;
float objectC = 0;
float ambientC = 0;
unsigned long lastReadMs = 0;
unsigned long lastBeepMs = 0;
bool beepOn = false;

float shown(float c) {
  return fahrenheit ? c * 9.0 / 5.0 + 32.0 : c;
}

void drawScreen() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("OBJECT");
  display.setCursor(0, 10);
  display.setTextSize(2);
  display.print(shown(objectC), 1);
  display.print(fahrenheit ? " F" : " C");

  display.setTextSize(1);
  display.setCursor(0, 36);
  display.print("AMBIENT ");
  display.print(shown(ambientC), 1);
  display.print(fahrenheit ? " F" : " C");

  display.setCursor(0, 52);
  display.print(hot ? "HOT! stay back" : "surface OK");
  display.display();
}

void checkUnitButton() {
  bool now = digitalRead(PIN_UNIT);
  if (lastUnit == HIGH && now == LOW) {
    fahrenheit = !fahrenheit;
  }
  lastUnit = now;
}

void updateAlarm() {
  if (!hot && objectC >= HOT_C) hot = true;
  if (hot && objectC < CLEAR_C) hot = false;

  digitalWrite(PIN_LED_HOT, hot ? HIGH : LOW);
  if (!hot) {
    digitalWrite(PIN_BUZZ, LOW);
    return;
  }
  // beep on for 250 ms, off for 250 ms
  if (millis() - lastBeepMs > 250) {
    lastBeepMs = millis();
    beepOn = !beepOn;
    digitalWrite(PIN_BUZZ, beepOn ? HIGH : LOW);
  }
}

void setup() {
  pinMode(PIN_BUZZ, OUTPUT);
  pinMode(PIN_LED_HOT, OUTPUT);
  pinMode(PIN_UNIT, INPUT_PULLUP);
  digitalWrite(PIN_BUZZ, LOW);
  digitalWrite(PIN_LED_HOT, LOW);
  Serial.begin(115200);

  Wire.begin(21, 22);
  if (!mlx.begin()) {
    Serial.println("MLX90614 not found at 0x5A");
  }
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED not found at 0x3C");
    while (true) {
    }
  }
  display.clearDisplay();
  display.display();
}

void loop() {
  checkUnitButton();

  if (millis() - lastReadMs > 500) {
    lastReadMs = millis();
    objectC = mlx.readObjectTempC();
    ambientC = mlx.readAmbientTempC();
    Serial.print("object ");
    Serial.print(objectC);
    Serial.print(" C, ambient ");
    Serial.print(ambientC);
    Serial.println(" C");
    drawScreen();
  }
  updateAlarm();
  delay(10);
}

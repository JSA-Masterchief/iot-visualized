// Altimeter tracker on the Adafruit Feather M4 Express.
// A BME280 gives altitude. The ZERO button (D5) sets the current altitude
// as zero, and the screen shows the climb from there. The UNITS button
// (D6) switches metres and feet. The LED on D11 lights above +3 m.
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int ZERO_BUTTON = 5;
const int UNITS_BUTTON = 6;
const int LAMP_PIN = 11;
const float SEA_LEVEL_HPA = 1013.25;
const float WARN_M = 3.0;

Adafruit_BME280 bme;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

float zeroAltitude = 0;
bool useFeet = false;
bool lastZero = HIGH;
bool lastUnits = HIGH;
unsigned long lastDraw = 0;

float readAltitude() {
  return bme.readAltitude(SEA_LEVEL_HPA);
}

void drawScreen(float climbM) {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(useFeet ? "CLIMB ft" : "CLIMB m");
  display.print(climbM >= 0 ? "  +" : "  ");
  display.setTextSize(2);
  display.setCursor(0, 12);
  float shown = useFeet ? climbM * 3.28084 : climbM;
  display.print(shown, 1);
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(ZERO_BUTTON, INPUT_PULLUP);
  pinMode(UNITS_BUTTON, INPUT_PULLUP);
  pinMode(LAMP_PIN, OUTPUT);

  Wire.begin();
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  if (!bme.begin(0x77)) {
    display.clearDisplay();
    display.setCursor(0, 0);
    display.print("NO BME280");
    display.display();
    while (true) {}
  }
  zeroAltitude = readAltitude();
}

void loop() {
  bool zeroBtn = digitalRead(ZERO_BUTTON);
  if (zeroBtn == LOW && lastZero == HIGH) {
    zeroAltitude = readAltitude();
    Serial.println("zero set");
    delay(30);
  }
  lastZero = zeroBtn;

  bool unitsBtn = digitalRead(UNITS_BUTTON);
  if (unitsBtn == LOW && lastUnits == HIGH) {
    useFeet = !useFeet;
    delay(30);
  }
  lastUnits = unitsBtn;

  if (millis() - lastDraw >= 250) {
    lastDraw = millis();
    float climbM = readAltitude() - zeroAltitude;
    digitalWrite(LAMP_PIN, climbM > WARN_M ? HIGH : LOW);
    drawScreen(climbM);
    Serial.println(climbM, 2);
  }
}

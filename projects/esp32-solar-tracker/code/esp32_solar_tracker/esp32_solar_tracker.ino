// Two-sensor solar tracker on an ESP32 DevKitC.
// TEMT6000 west sensor on GPIO34, east sensor on GPIO35 (each with a 10 kOhm pull-down).
// Servo signal on GPIO23 (5 V supply). OLED on SDA GPIO21 / SCL GPIO22.
// Mode button on GPIO17: toggles AUTO and MANUAL.

#include <Wire.h>
#include <Adafruit_SSD1306.h>

const int WEST_PIN = 34;
const int EAST_PIN = 35;
const int SERVO_PIN = 23;
const int BTN_PIN = 17;
const int DEAD = 60;         // raw ADC counts: smaller differences do nothing
const int NIGHT = 150;       // both sides below this means night
const int STEP_DEG = 1;
const int MIN_DEG = 20;
const int MAX_DEG = 160;

Adafruit_SSD1306 display(128, 32, &Wire, -1);
int angle = 90;
bool autoMode = true;
bool lastBtn = HIGH;
int west = 0, east = 0;
bool night = false;

int readAvg(int pin) {
  long sum = 0;
  for (int i = 0; i < 8; i++) sum += analogRead(pin);
  return sum / 8;
}

void setAngle(int deg) {
  angle = constrain(deg, MIN_DEG, MAX_DEG);
  int us = 500 + angle * 2000 / 180;
  ledcWrite(SERVO_PIN, (uint32_t)us * 65535UL / 20000UL);
}

void draw() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("W ");
  display.print(west);
  display.print("  E ");
  display.print(east);
  display.setCursor(0, 11);
  display.print("Angle ");
  display.print(angle);
  display.print(" deg");
  display.setCursor(0, 22);
  if (night) display.print("NIGHT: parked");
  else display.print(autoMode ? "AUTO" : "MANUAL");
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  analogReadResolution(12);
  ledcAttach(SERVO_PIN, 50, 16);
  Wire.begin(21, 22);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  setAngle(90);
}

void loop() {
  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) {
    autoMode = !autoMode;
    delay(30);
  }
  lastBtn = b;

  west = readAvg(WEST_PIN);
  east = readAvg(EAST_PIN);
  night = (west < NIGHT && east < NIGHT);

  if (night) {
    // park the panel flat, a step at a time
    if (angle > 90) setAngle(angle - STEP_DEG);
    else if (angle < 90) setAngle(angle + STEP_DEG);
  } else if (autoMode) {
    if (west - east > DEAD) setAngle(angle - STEP_DEG);     // west brighter: turn west
    else if (east - west > DEAD) setAngle(angle + STEP_DEG); // east brighter: turn east
  }

  draw();
  Serial.printf("west=%d east=%d angle=%d mode=%s night=%d\n",
                west, east, angle, autoMode ? "auto" : "manual", night);
  delay(60);
}

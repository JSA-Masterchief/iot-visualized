// Step counter on an ESP32-C6: LIS3DH and 128x32 OLED on I2C (SDA GPIO22, SCL GPIO23),
// buzzer GPIO11, goal LED GPIO19, reset button GPIO1 to GND.
#include <Wire.h>
#include <Preferences.h>
#include <Adafruit_LIS3DH.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SDA_PIN = 22;
const int SCL_PIN = 23;
const int BUZZ_PIN = 11;
const int GOAL_LED = 19;
const int RESET_PIN = 1;
const float STRIDE_M = 0.72;             // metres per step: change to your own stride
const int GOAL_STEPS = 1000;
const float PEAK_G = 11.8;               // acceleration magnitude (m/s^2) that counts as a step peak
const float RESET_G = 10.2;              // the magnitude must fall back below this before the next peak
const unsigned long MIN_STEP_MS = 280;   // steps cannot come faster than this

Adafruit_LIS3DH accel;
Adafruit_SSD1306 display(128, 32, &Wire, -1);
Preferences prefs;
long steps = 0;
bool above = false;
unsigned long lastStepAt = 0;
bool goalShown = false;
bool lastReset = HIGH;
unsigned long resetDownAt = 0;

void saveSteps() { prefs.putLong("steps", steps); }

void celebrate() {
  const int notes[] = {880, 1046, 1318, 1760};
  for (int n : notes) { tone(BUZZ_PIN, n, 120); delay(140); }
  digitalWrite(GOAL_LED, HIGH);
}

void setup() {
  Serial.begin(115200);
  pinMode(RESET_PIN, INPUT_PULLUP);
  pinMode(GOAL_LED, OUTPUT);
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
  if (!accel.begin(0x18) && !accel.begin(0x19)) {    // SDO low = 0x18, SDO high = 0x19
    Serial.println("LIS3DH not found");
    while (true) delay(1000);
  }
  accel.setRange(LIS3DH_RANGE_4_G);
  prefs.begin("steps", false);
  steps = prefs.getLong("steps", 0);
  goalShown = steps >= GOAL_STEPS;
  if (goalShown) digitalWrite(GOAL_LED, HIGH);
}

void drawScreen() {
  display.clearDisplay();
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.print(steps);
  display.setTextSize(1);
  display.setCursor(0, 22);
  display.print(steps * STRIDE_M / 1000.0, 2);
  display.print(" km  goal ");
  display.print(GOAL_STEPS);
  display.display();
}

void loop() {
  sensors_event_t event;
  accel.getEvent(&event);
  float g = sqrt(event.acceleration.x * event.acceleration.x +
                 event.acceleration.y * event.acceleration.y +
                 event.acceleration.z * event.acceleration.z);

  unsigned long now = millis();
  if (!above && g > PEAK_G && now - lastStepAt > MIN_STEP_MS) {
    above = true;                          // a step peak starts
    lastStepAt = now;
    steps++;
    saveSteps();
  } else if (above && g < RESET_G) {
    above = false;                         // the peak is over; wait for the next one
  }

  if (!goalShown && steps >= GOAL_STEPS) {
    goalShown = true;
    celebrate();
  }

  bool reset = digitalRead(RESET_PIN);
  if (lastReset == HIGH && reset == LOW) resetDownAt = now;
  if (lastReset == LOW && reset == HIGH && now - resetDownAt > 1000) {
    steps = 0;
    goalShown = false;
    digitalWrite(GOAL_LED, LOW);
    saveSteps();
  }
  lastReset = reset;

  static unsigned long lastDraw = 0;
  if (now - lastDraw > 200) {
    lastDraw = now;
    drawScreen();
    Serial.print("steps "); Serial.println(steps);
  }
  delay(20);
}

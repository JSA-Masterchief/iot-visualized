// Time-of-flight radar on an ESP32 DevKitC.
// Servo signal on GPIO23 (servo powered from 5 V), VL53L0X and OLED on the
// I2C bus (SDA GPIO21, SCL GPIO22), button on GPIO17, scan LED on GPIO25.

#include <Wire.h>
#include <Adafruit_VL53L0X.h>
#include <Adafruit_SSD1306.h>

const int SERVO_PIN = 23;
const int BTN_PIN = 17;
const int LED_PIN = 25;
const int STEP_DEG = 3;
const int N = 180 / STEP_DEG + 1;      // 61 angles
const int MAX_MM = 1000;               // distances above this draw as the full height

Adafruit_VL53L0X lox;
Adafruit_SSD1306 display(128, 32, &Wire, -1);
int profile[N];                        // distance in mm, -1 when no valid reading
bool scanning = false;
bool lastBtn = HIGH;
int closestAngle = 0;
int closestMM = 0;

void setAngle(int deg) {
  int us = 500 + deg * 2000 / 180;     // 0.5 to 2.5 ms
  ledcWrite(SERVO_PIN, (uint32_t)us * 65535UL / 20000UL);
}

int readMM() {
  VL53L0X_RangingMeasurementData_t m;
  lox.rangingTest(&m, false);
  if (m.RangeStatus == 4) return -1;   // out of range
  return m.RangeMilliMeter;
}

void drawProfile() {
  display.clearDisplay();
  for (int i = 0; i < N; i++) {
    int mm = profile[i];
    if (mm < 0) continue;
    int h = map(constrain(mm, 0, MAX_MM), 0, MAX_MM, 0, 31);
    int x = i * 2;
    display.drawFastVLine(x, 31 - h, h, SSD1306_WHITE);
  }
  display.display();
}

void drawIdle() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("Press button to scan");
  display.setCursor(0, 12);
  display.print("Closest: ");
  display.print(closestMM);
  display.print(" mm");
  display.setCursor(0, 24);
  display.print("at ");
  display.print(closestAngle);
  display.print(" degrees");
  display.display();
}

void sweep() {
  closestMM = 99999;
  for (int i = 0; i < N; i++) {
    int deg = i * STEP_DEG;
    setAngle(deg);
    delay(40);                         // let the servo arrive
    profile[i] = readMM();
    if (profile[i] >= 0 && profile[i] < closestMM) {
      closestMM = profile[i];
      closestAngle = deg;
    }
  }
  if (closestMM == 99999) closestMM = -1;
  Serial.print("Sweep done. Closest ");
  Serial.print(closestMM);
  Serial.print(" mm at ");
  Serial.print(closestAngle);
  Serial.println(" degrees");
  drawProfile();
  delay(1500);
  setAngle(0);
}

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(SERVO_PIN, 50, 16);
  Wire.begin(21, 22);
  if (!lox.begin()) Serial.println("VL53L0X not found");
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  for (int i = 0; i < N; i++) profile[i] = -1;
  setAngle(0);
  drawIdle();
}

void loop() {
  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) {
    scanning = !scanning;
    delay(30);
  }
  lastBtn = b;

  digitalWrite(LED_PIN, scanning ? HIGH : LOW);
  if (scanning) {
    sweep();
  } else {
    drawIdle();
    delay(100);
  }
}

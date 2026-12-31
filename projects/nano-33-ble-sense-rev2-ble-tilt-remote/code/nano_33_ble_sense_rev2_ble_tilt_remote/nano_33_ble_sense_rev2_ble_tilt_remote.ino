// Tilt gesture remote on the Arduino Nano 33 BLE Sense Rev2.
// The on-board BMI270 is read for tilt (left/right) and flip (face down).
// Each gesture is sent as a byte over Bluetooth LE: 1 left, 2 right, 3 flip.
// The RGB LED on D3/D5/D6 shows the last gesture, the buzzer on D9 clicks,
// the calibrate button on D2 stores the level pose, and the pot on A0 sets
// how far the board must tilt.
#include <ArduinoBLE.h>
#include <Arduino_BMI270_BMM150.h>

const int RED_PIN = 3;
const int GREEN_PIN = 5;
const int BLUE_PIN = 6;
const int BUZZER_PIN = 9;
const int CALIBRATE_PIN = 2;
const int LINK_LED = 4;
const int SENS_PIN = A0;

BLEService remoteService("19B20000-E8F2-537E-4F6C-D104768A1214");
BLEUnsignedCharCharacteristic gestureChar(
    "19B20001-E8F2-537E-4F6C-D104768A1214", BLERead | BLENotify);

float levelX = 0, levelY = 0;
float threshold = 0.5;
bool lastButton = HIGH;
unsigned long lastGesture = 0;
int lastSent = 0;

void setColour(int r, int g, int b) {
  analogWrite(RED_PIN, r);
  analogWrite(GREEN_PIN, g);
  analogWrite(BLUE_PIN, b);
}

void sendGesture(byte code, int r, int g, int b) {
  gestureChar.writeValue(code);
  setColour(r, g, b);
  tone(BUZZER_PIN, 2000, 40);
  lastSent = code;
  Serial.print("gesture ");
  Serial.println(code);
}

void calibrate() {
  float x, y, z;
  while (!IMU.accelerationAvailable()) {}
  IMU.readAcceleration(x, y, z);
  levelX = x;
  levelY = y;
  Serial.println("level stored");
  setColour(0, 60, 0);
}

void setup() {
  Serial.begin(115200);
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(CALIBRATE_PIN, INPUT_PULLUP);
  pinMode(LINK_LED, OUTPUT);

  if (!IMU.begin()) {
    Serial.println("IMU not found");
    setColour(255, 0, 0);
    while (true) {}
  }
  if (!BLE.begin()) {
    Serial.println("BLE failed");
    setColour(255, 0, 0);
    while (true) {}
  }

  BLE.setLocalName("Tilt Remote");
  BLE.setAdvertisedService(remoteService);
  remoteService.addCharacteristic(gestureChar);
  BLE.addService(remoteService);
  gestureChar.writeValue((byte)0);
  BLE.advertise();

  calibrate();
}

void loop() {
  bool button = digitalRead(CALIBRATE_PIN);
  if (button == LOW && lastButton == HIGH) {
    calibrate();
    delay(30);
  }
  lastButton = button;

  threshold = 0.3 + (analogRead(SENS_PIN) / 1023.0) * 0.6;   // 0.3 g .. 0.9 g

  BLEDevice central = BLE.central();
  digitalWrite(LINK_LED, central ? HIGH : LOW);
  if (!central) {
    BLE.advertise();
  }

  if (!IMU.accelerationAvailable()) return;
  float x, y, z;
  IMU.readAcceleration(x, y, z);

  float dx = x - levelX;
  float dy = y - levelY;

  if (millis() - lastGesture > 800) {
    if (z < -0.7) {
      sendGesture(3, 255, 180, 0);            // flipped face down: yellow
      lastGesture = millis();
    } else if (dx > threshold) {
      sendGesture(2, 0, 0, 255);              // tilted right: blue
      lastGesture = millis();
    } else if (dx < -threshold) {
      sendGesture(1, 255, 0, 0);              // tilted left: red
      lastGesture = millis();
    }
  }

  static unsigned long lastPrint = 0;
  if (millis() - lastPrint >= 1000) {
    lastPrint = millis();
    Serial.print("threshold g ");
    Serial.println(threshold, 2);
  }
  delay(20);
}

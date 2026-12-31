// Distance bar on a XIAO ESP32-S3: Grove ultrasonic SIG on D1, 24-segment bargraph on I2C (SDA D4, SCL D5).
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

const int SIG_PIN = D1;
const int SDA_PIN = D4;
const int SCL_PIN = D5;
const int NEAR_CM = 15;      // closer than this is red
const int FAR_CM = 100;      // farther than this is an empty bar

Adafruit_24bargraph bars;

long readCm() {
  pinMode(SIG_PIN, OUTPUT);
  digitalWrite(SIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(SIG_PIN, HIGH);
  delayMicroseconds(5);
  digitalWrite(SIG_PIN, LOW);
  pinMode(SIG_PIN, INPUT);
  long us = pulseIn(SIG_PIN, HIGH, 25000);
  if (us == 0) return FAR_CM;          // nothing came back: treat as far away
  return us / 58;
}

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);
  bars.begin(0x70);
}

void loop() {
  long cm = constrain(readCm(), NEAR_CM, FAR_CM);
  int lit = map(cm, FAR_CM, NEAR_CM, 0, 24);     // closer = more segments
  for (int i = 0; i < 24; i++) {
    uint8_t colour = LED_OFF;
    if (i < lit) colour = (i < 12) ? LED_GREEN : (i < 19 ? LED_YELLOW : LED_RED);
    bars.setBar(i, colour);
  }
  bars.writeDisplay();
  Serial.print("distance "); Serial.print(cm); Serial.println(" cm");
  delay(80);
}

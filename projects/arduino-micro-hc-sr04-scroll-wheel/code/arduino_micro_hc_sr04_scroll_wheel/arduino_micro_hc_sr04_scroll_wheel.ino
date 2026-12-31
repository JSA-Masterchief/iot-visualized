// Hand-wave scroll wheel for the Arduino Micro.
// An HC-SR04 on D9 (trigger) and D10 (echo) measures the hand distance.
// Close (under 15 cm) scrolls up, far (over 25 cm) scrolls down, and the
// band between is still. The button on D4 left-clicks.
#include <Mouse.h>

const int TRIG_PIN = 9;
const int ECHO_PIN = 10;
const int CLICK_PIN = 4;
const long NEAR_CM = 15;
const long FAR_CM = 25;

unsigned long lastStep = 0;
bool lastClick = HIGH;

long readCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long us = pulseIn(ECHO_PIN, HIGH, 30000);   // 30 ms timeout, about 5 m
  if (us == 0) return 999;                    // no echo: far away
  return us / 58;                             // round trip, cm
}

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(CLICK_PIN, INPUT_PULLUP);
  Mouse.begin();
}

void loop() {
  long cm = readCm();

  if (millis() - lastStep >= 500) {
    if (cm < NEAR_CM) {
      Mouse.move(0, 0, 1);            // scroll up
      lastStep = millis();
    } else if (cm > FAR_CM) {
      Mouse.move(0, 0, -1);           // scroll down
      lastStep = millis();
    }
  }

  bool click = (digitalRead(CLICK_PIN) == LOW);
  if (click && !lastClick) {
    Mouse.click(MOUSE_LEFT);
  }
  lastClick = click;

  delay(60);
}

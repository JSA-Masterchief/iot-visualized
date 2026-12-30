// Minute hand on a stepper: the DS1307's minute sets where the hand points; it moves once a minute.
// Wiring: DS1307 5V -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (CR1220 cell in the breakout)
//         ULN2003A IN1-IN4 -> D8-D11, E -> GND_1, COM -> 5V; motor RED -> 5V, BLUE/PINK/YELLOW/ORANGE -> OUT1-OUT4
// Libraries: "RTClib", "Stepper" (ships with the IDE)

#include <Wire.h>
#include <RTClib.h>
#include <Stepper.h>

RTC_DS1307 rtc;
Stepper motor(2048, 8, 10, 9, 11);      // IN1, IN3, IN2, IN4 order
const long STEPS_PER_REV = 2048;        // approximate: the gear ratio is near 64:1, not exact
long handStep = 0;                      // where the hand is, counted from power-up
int lastMinute = -1;

void setup() {
  Serial.begin(9600);
  motor.setSpeed(12);
  if (!rtc.begin()) {
    Serial.println("DS1307 not found: check wiring");
    while (true) {}
  }
  if (!rtc.isrunning()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  }
}

void loop() {
  DateTime now = rtc.now();
  if (now.minute() != lastMinute) {
    lastMinute = now.minute();
    long target = (long)now.minute() * STEPS_PER_REV / 60;   // 60 minutes is one full turn
    motor.step((int)(target - handStep));
    handStep = target;
    Serial.print("minute ");
    Serial.println(now.minute());
  }
  delay(1000);
}

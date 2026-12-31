// Parking beeper for the Adafruit ItsyBitsy M4 with a VL53L0X.
// Under 600 mm the buzzer on D9 beeps, faster as the object gets closer.
// Under 150 mm the red LED on D11 lights and the buzzer stays on.
// Above 600 mm the green LED on D10 is on. The mute button on D2 silences
// the buzzer; the LEDs keep working.
#include <Wire.h>
#include <Adafruit_VL53L0X.h>

const int BUZZER_PIN = 9;
const int CLEAR_LED = 10;
const int STOP_LED = 11;
const int MUTE_BUTTON = 2;
const int FAR_MM = 600;
const int STOP_MM = 150;

Adafruit_VL53L0X sensor;
bool muted = false;
bool lastMute = HIGH;
unsigned long lastBeep = 0;

void setup() {
  Serial.begin(115200);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(CLEAR_LED, OUTPUT);
  pinMode(STOP_LED, OUTPUT);
  pinMode(MUTE_BUTTON, INPUT_PULLUP);

  if (!sensor.begin()) {
    Serial.println("VL53L0X not found");
    while (true) {}
  }
}

void loop() {
  bool mute = digitalRead(MUTE_BUTTON);
  if (mute == LOW && lastMute == HIGH) {
    muted = !muted;
    if (muted) noTone(BUZZER_PIN);
    delay(30);
  }
  lastMute = mute;

  VL53L0X_RangingMeasurementData_t m;
  sensor.rangingTest(&m, false);
  int mm = (m.RangeStatus != 4) ? m.RangeMilliMeter : 8190;   // 4 = out of range
  Serial.println(mm);

  if (mm > FAR_MM) {
    digitalWrite(CLEAR_LED, HIGH);
    digitalWrite(STOP_LED, LOW);
    noTone(BUZZER_PIN);
  } else {
    digitalWrite(CLEAR_LED, LOW);
    digitalWrite(STOP_LED, mm < STOP_MM ? HIGH : LOW);

    if (!muted) {
      if (mm < STOP_MM) {
        tone(BUZZER_PIN, 2500);                       // continuous at close range
      } else {
        unsigned long gap = map(mm, STOP_MM, FAR_MM, 60, 600);   // ms between beeps
        if (millis() - lastBeep >= gap) {
          lastBeep = millis();
          tone(BUZZER_PIN, 2000, 60);
        }
      }
    }
  }
  delay(30);
}

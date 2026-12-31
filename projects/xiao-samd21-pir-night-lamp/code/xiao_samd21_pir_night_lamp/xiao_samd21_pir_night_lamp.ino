// PIR night lamp on the Seeed XIAO SAMD21.
// Motion on D0 (PIR) lights the lamp on D2 for the time set by the pot on D1
// (5 to 60 s), but only when the BH1750 on D4/D5 reads under 20 lux.
// The button on D3 holds the lamp on, and a second press returns to automatic.
#include <Wire.h>
#include <BH1750.h>

const int PIR_PIN = 0;
const int LAMP_PIN = 2;
const int TIMER_PIN = 1;
const int HOLD_BUTTON = 3;
const float DARK_LUX = 20.0;

BH1750 lightMeter;
bool holdOn = false;
bool lastHold = HIGH;
unsigned long lampUntil = 0;
bool lampOn = false;
bool lastPir = LOW;
float lux = 0;
unsigned long lastLux = 0;

unsigned long onTimeMs() {
  return 5000UL + (unsigned long)analogRead(TIMER_PIN) * 55000UL / 1023UL;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  pinMode(LAMP_PIN, OUTPUT);
  pinMode(HOLD_BUTTON, INPUT_PULLUP);

  Wire.begin();
  lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
}

void loop() {
  bool hold = digitalRead(HOLD_BUTTON);
  if (hold == LOW && lastHold == HIGH) {
    holdOn = !holdOn;
    Serial.print("hold ");
    Serial.println(holdOn ? "on" : "off");
    delay(30);
  }
  lastHold = hold;

  if (millis() - lastLux >= 500) {
    lastLux = millis();
    lux = lightMeter.readLightLevel();
  }

  bool pir = digitalRead(PIR_PIN);
  if (pir == HIGH && lastPir == LOW && lux < DARK_LUX) {
    lampUntil = millis() + onTimeMs();       // motion in the dark: start the timer
    Serial.println("motion in the dark");
  }
  lastPir = pir;

  lampOn = holdOn || (millis() < lampUntil);
  digitalWrite(LAMP_PIN, lampOn ? HIGH : LOW);

  delay(20);
}

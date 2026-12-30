// Constant-current LED load tester: PWM on a MOSFET board drives an LED; the INA219 measures current; the loop holds the target.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot
//         INA219 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA; VIN+ (VINP) -> 5V; VIN- (VINM) -> MOSFET board VIN
//         MOSFET board VCC -> 5V, GND -> GND_2, SIG -> D9; VOUT -> LED anode through 220 Ohm; LED cathode -> GND_1
//         pot CCW -> GND_1, CW -> 5V, WIPER -> A0
//         SET button leg 1a -> D6, diagonal leg 2b -> GND_1
// Libraries: "Adafruit INA219", "LiquidCrystal"

#include <Wire.h>
#include <Adafruit_INA219.h>
#include <LiquidCrystal.h>

Adafruit_INA219 ina;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7
const int PWM_PIN = 9;
const int POT_PIN = A0;
const int SET_BUTTON = 6;
const float CUTOFF_MA = 25.0;            // above this the load is switched off and FAULT shows
int duty = 0;                            // 0 to 255
bool running = false;
bool fault = false;
float measuredMa = 0.0;
float targetMa = 0.0;

bool pressed(int pin) {
  if (digitalRead(pin) == LOW) {
    delay(30);
    if (digitalRead(pin) == LOW) {
      while (digitalRead(pin) == LOW) {}
      return true;
    }
  }
  return false;
}

void setup() {
  Serial.begin(9600);
  pinMode(PWM_PIN, OUTPUT);
  pinMode(SET_BUTTON, INPUT_PULLUP);
  lcd.begin(16, 2);
  if (!ina.begin()) {
    lcd.print("No INA219");
    while (true) {}
  }
  ina.setCalibration_32V_2A();
  analogWrite(PWM_PIN, 0);
  lcd.print("LED load tester");
  delay(800);
}

void loop() {
  if (pressed(SET_BUTTON)) {
    if (fault) {
      fault = false;                     // clear the fault
    } else {
      running = !running;
      if (!running) duty = 0;
    }
  }

  targetMa = analogRead(POT_PIN) * 25.0 / 1023.0;   // 0 to 25 mA
  measuredMa = ina.getCurrent_mA();

  if (measuredMa > CUTOFF_MA) {
    fault = true;
    running = false;
  }

  if (running && !fault) {
    // Proportional-style step: move the duty cycle one step toward the target each pass.
    if (measuredMa < targetMa - 0.3) duty = min(255, duty + 2);
    else if (measuredMa > targetMa + 0.3) duty = max(0, duty - 2);
  } else {
    duty = 0;
  }
  analogWrite(PWM_PIN, duty);

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("target ");
  lcd.print(targetMa, 1);
  lcd.print(" mA");
  lcd.setCursor(0, 1);
  if (fault) {
    lcd.print("FAULT over 25 mA");
  } else {
    lcd.print("now ");
    lcd.print(measuredMa, 1);
    lcd.print(" mA  ");
    lcd.print(running ? "RUN" : "off");
  }

  Serial.print("target ");
  Serial.print(targetMa, 2);
  Serial.print(" measured ");
  Serial.print(measuredMa, 2);
  Serial.print(" duty ");
  Serial.println(duty);
  delay(100);
}

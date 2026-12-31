// TB67H420FTG test: ramp motor A forward then reverse. INA1/INA2 set direction, PWMA sets speed.
// Wiring: GND -> GND, INA1 -> D8, INA2 -> D7, PWMA -> D9. Motor supply (10 V to 47 V) goes on VIN, not on the Uno.

const int INA1 = 8;
const int INA2 = 7;
const int PWMA = 9;

void ramp(bool forward) {
  digitalWrite(INA1, forward ? HIGH : LOW);
  digitalWrite(INA2, forward ? LOW : HIGH);
  for (int s = 0; s <= 255; s += 5) {
    analogWrite(PWMA, s);
    delay(40);
  }
  analogWrite(PWMA, 0);
  delay(1000);
}

void setup() {
  pinMode(INA1, OUTPUT);
  pinMode(INA2, OUTPUT);
  pinMode(PWMA, OUTPUT);
  analogWrite(PWMA, 0);
}

void loop() {
  ramp(true);
  ramp(false);
}

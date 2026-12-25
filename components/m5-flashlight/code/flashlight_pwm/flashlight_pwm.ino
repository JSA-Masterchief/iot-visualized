// Ramp the flashlight with PWM
// Ramps the unit's light-control input on D9 up and down with PWM.
// Wiring: LIGHT_CTL -> D9
const int CTL = 9;

void setup() {
  pinMode(CTL, OUTPUT);
}

void loop() {
  for (int v = 0; v <= 255; v++) { analogWrite(CTL, v); delay(10); }
  for (int v = 255; v >= 0; v--) { analogWrite(CTL, v); delay(10); }
}

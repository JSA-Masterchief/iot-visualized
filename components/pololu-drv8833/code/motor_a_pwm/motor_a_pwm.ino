// DRV8833 test: motor A forward at 60 percent, stop, reverse at 60 percent, stop.
// Wiring: AIN1 -> D5 (PWM), AIN2 -> D6 (PWM), GND -> GND, SLP -> 5V.
// Motor A goes across AOUT1 and AOUT2. The motor supply goes on VIN (2.7 to 10.8 V), not to the Uno.
// Both inputs low disables the outputs (the page: inputs are pulled low, so the outputs are off by default).

const int AIN1 = 5;
const int AIN2 = 6;

void setup() {
  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
}

void loop() {
  analogWrite(AIN2, 0);
  analogWrite(AIN1, 153);      // 60 percent of 255
  delay(2000);
  analogWrite(AIN1, 0);        // both low: outputs off, the motor coasts
  delay(1000);
  analogWrite(AIN1, 0);
  analogWrite(AIN2, 153);
  delay(2000);
  analogWrite(AIN2, 0);
  delay(1000);
}

// Submersible pump: on for 3 s through a driver (keep the pump under water!)
// Wiring (through a DRV8833 or TB6612 board, never straight from the Arduino):
//   D5 -> driver IN1, D6 -> driver IN2, driver OUT1/OUT2 -> the motor's two leads,
//   motor supply -> driver VM, grounds joined.

const int IN1 = 5;
const int IN2 = 6;

void setup() {
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
}

void loop() {
  analogWrite(IN1, 200); analogWrite(IN2, 0);    // forward at about 80 %
  delay(2000);
  analogWrite(IN1, 0);   analogWrite(IN2, 0);    // coast
  delay(1000);
  analogWrite(IN1, 0);   analogWrite(IN2, 200);  // reverse
  delay(2000);
  analogWrite(IN1, 0);   analogWrite(IN2, 0);
  delay(1000);
}

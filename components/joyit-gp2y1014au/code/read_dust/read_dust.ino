// Read the GP2Y1014AU dust sensor: pulse ILED on pin 2, sample OUT on A0 during the pulse.
// Timing (0.28 ms sample point, 0.32 ms pulse, 9.68 ms off time) follows the Sharp sensor's usual cycle.
const int ILED = 2;

void setup() {
  Serial.begin(9600);
  pinMode(ILED, OUTPUT);
  digitalWrite(ILED, HIGH);    // LED off (the sensor's LED input is active low)
}

void loop() {
  digitalWrite(ILED, LOW);     // LED on
  delayMicroseconds(280);
  int raw = analogRead(A0);
  delayMicroseconds(40);
  digitalWrite(ILED, HIGH);    // LED off
  float volts = raw * 5.0 / 1023.0;
  Serial.print("OUT = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delayMicroseconds(9680);
  delay(500);
}

// Read the pH sensor's analog output on A0 once a second and print it in volts.
// The sketch does not convert the voltage to pH. Calibrate against buffer solutions first.
const float VREF = 5.0;  // Uno ADC reference (the board's 5 V supply)

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * VREF / 1023.0;
  Serial.print("A0 volts: ");
  Serial.println(volts, 3);
  delay(1000);
}

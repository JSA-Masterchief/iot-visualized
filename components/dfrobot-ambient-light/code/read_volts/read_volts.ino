// Read the ambient light sensor's analog output on A0 and print it in volts once a second.
// The wiki gives no lux conversion, so the sketch prints volts only.
const float VREF = 5.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * VREF / 1023.0;
  Serial.print("light volts: ");
  Serial.println(volts, 3);
  delay(1000);
}

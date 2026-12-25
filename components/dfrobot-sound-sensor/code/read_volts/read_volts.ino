// Read the sound level sensor's analog output on A0 and print it in volts. The output is about 0.6 V to 2.6 V.
// The wiki gives no dB conversion, so the sketch prints volts only.
const float VREF = 5.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * VREF / 1023.0;
  Serial.print("sound volts: ");
  Serial.println(volts, 3);
  delay(200);
}

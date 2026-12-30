// ACS712-05B on the Uno: VIOUT on A0. The output sits near VCC/2 at zero current and moves 185 mV per amp
// for the 05B variant (66 for the 30A, 100 for the 20A: change SENS accordingly).
const int PIN_OUT = A0;
const float SENS = 0.185;   // volts per amp

void setup() {
  Serial.begin(9600);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 200; i++) sum += analogRead(PIN_OUT);
  float volts = (sum / 200.0) * 5.0 / 1023.0;
  float amps = (volts - 2.5) / SENS;
  Serial.print("current = ");
  Serial.print(amps, 2);
  Serial.println(" A");
  delay(500);
}

// 10 kOhm NTC on A0 using the B-parameter equation.
// Wiring: 5V -> NTC -> A0 -> 10 kOhm -> GND

const float R_FIXED = 10000.0, R25 = 10000.0, B = 3977.0, T25 = 298.15;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float raw = analogRead(A0);
  float r = R_FIXED * (1023.0 / raw - 1.0);            // NTC resistance
  float k = 1.0 / (1.0 / T25 + log(r / R25) / B);      // kelvin
  Serial.print(k - 273.15, 1);
  Serial.println(" C");
  delay(1000);
}

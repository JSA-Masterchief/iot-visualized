// Read a zener's breakdown voltage on A0.
// Wiring: 5V -> 1 kOhm -> zener cathode (band) and A0; zener anode -> GND.
// The reading is only roughly the nominal VZ: at 1 kOhm from 5 V the zener carries about 3 mA to 4 mA,
// which is below the sheet's test current, so the knee is soft.

const float VZ_NOMINAL = 4.3;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("node volts: ");
  Serial.println(v, 2);
  delay(500);
}

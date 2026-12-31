// SparkFun INA169 current monitor: turn VOUT into amps, no library.
// Wiring: VCC -> 5V, GND -> GND, VOUT -> A0. Put the load's positive supply wire through VIN+ then VIN-, so the current flows through
// the 10 ohm shunt (the supply side goes to VIN+). The INA169 measures DC only.
// Is = Vout * 1000 / (Rs * Rl) with the board's Rs = 10 ohm and Rl = 10 kOhm (guide): amps = Vout / 100.

const int SENSE = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float vout = analogRead(SENSE) * 5.0 / 1023.0;
  float amps = vout * 1000.0 / (10.0 * 10000.0);
  Serial.print(vout, 3);
  Serial.print(" V   ");
  Serial.print(amps * 1000.0, 2);
  Serial.println(" mA");
  delay(300);
}

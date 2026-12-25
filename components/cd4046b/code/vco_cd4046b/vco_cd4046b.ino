// CD4046B: measure the frequency of the VCO output (pin 4, wired to D2) and print it once a second.
// R1 and C1 are not on the chip: fit them as the datasheet describes, or the output stays quiet.
// Wiring: VCO OUT (4) -> D2, INHIBIT (5) -> GND (VCO on), VDD (16) -> 5V, VSS (8) -> GND.

const int VCO_PIN = 2;

void setup() {
  pinMode(VCO_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  unsigned long high = pulseIn(VCO_PIN, HIGH, 100000UL);
  unsigned long low = pulseIn(VCO_PIN, LOW, 100000UL);
  if (high == 0 || low == 0) {
    Serial.println("no VCO output: check R1, C1 and VCO IN");
  } else {
    float periodUs = (float)(high + low);
    Serial.print("VCO frequency: ");
    Serial.print(1000000.0 / periodUs);
    Serial.println(" Hz");
  }
  delay(1000);
}

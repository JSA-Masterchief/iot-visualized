// SparkFun Energy Harvester (LTC3588): watch the power-good output, no library.
// Wiring: VIN -> 5V, GND -> GND, EN (the chip's PGOOD output) -> D2. In a real harvester VIN comes from a solar cell or a rectified
// source and the Arduino is powered from the VCC pin; here the Uno is only used to read the signal.
// PGOOD is high when the 3.3 V output is above 92% of its target (datasheet), referenced to the output rail.

const int PGOOD = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PGOOD, INPUT);
}

void loop() {
  Serial.println(digitalRead(PGOOD) ? "output in regulation" : "output not ready");
  delay(500);
}

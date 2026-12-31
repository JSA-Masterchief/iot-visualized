// Unit Tube Pressure (MCP-H10-B200KPPN): reads the analog output on A0 and converts it to kPa.
// The docs give the output as 0.1 to 3.1V and the formula P = K x Vout + B, with K = 100 and B = -110.
// Wiring: Grove black to GND, red to 5V, white (Analog Output) to A0. The yellow wire is not connected.
const float K = 100.0;
const float B = -110.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float vout = raw * 5.0 / 1023.0;      // Uno: 5 V reference
  float kpa = K * vout + B;
  Serial.print("Vout ");
  Serial.print(vout, 3);
  Serial.print(" V   pressure ");
  Serial.print(kpa, 1);
  Serial.println(" kPa");
  delay(500);
}

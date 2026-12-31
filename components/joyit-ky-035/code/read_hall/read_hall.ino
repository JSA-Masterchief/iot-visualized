// Read the KY-035 analog Hall sensor on A0 (Joy-IT manual wiring: S to analog pin A0).
// The output voltage rises with a north pole at the front (side marked ID) and falls with a south pole.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("Hall output ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(300);
}

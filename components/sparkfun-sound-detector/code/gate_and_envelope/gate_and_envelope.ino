// Print the gate state and the envelope level of the SparkFun Sound Detector.
// Wiring: VCC -> 5V, GND -> GND, GATE -> D2, ENVELOPE -> A0
// The gate goes high while sound is above the board's threshold. The envelope is an analog level,
// so read it with analogRead() and expect it to fall back slowly after a sound.

const int GATE_PIN = 2;
const int ENVELOPE_PIN = A0;

void setup() {
  Serial.begin(9600);
  pinMode(GATE_PIN, INPUT);
}

void loop() {
  int gate = digitalRead(GATE_PIN);
  int envelope = analogRead(ENVELOPE_PIN);
  Serial.print("gate ");
  Serial.print(gate);
  Serial.print("   envelope ");
  Serial.println(envelope);
  delay(100);
}

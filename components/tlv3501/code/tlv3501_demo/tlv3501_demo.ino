// TLV3501 comparator on the Uno: prints the state of OUT, read on D2.
// SHDN is tied to GND so the comparator stays on. The inputs are not wired in this model.
const int OUT_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(OUT_PIN, INPUT);
}

void loop() {
  int out = digitalRead(OUT_PIN);
  Serial.print("OUT = ");
  Serial.println(out ? "HIGH" : "LOW");
  delay(500);
}

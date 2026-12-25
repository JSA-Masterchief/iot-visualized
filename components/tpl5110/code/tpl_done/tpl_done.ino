// Do a short job, then tell the TPL5110 you are finished so it cuts power to your project.
// Wiring: VDD -> 5V, GND -> GND, Done -> D3. The DRV pin is the switched supply for your project (not wired here).
// The guide: "when the DONE pin goes from low to high, that will turn off the TPL's power transistor."

const int DONE_PIN = 3;

void setup() {
  pinMode(DONE_PIN, OUTPUT);
  digitalWrite(DONE_PIN, LOW);
  Serial.begin(9600);
  Serial.println("Working for 5 seconds before telling the TPL5110 to switch off...");
  delay(5000);
  Serial.println("Done: sending DONE high.");
  digitalWrite(DONE_PIN, HIGH);
}

void loop() {
  // Stay high, so the TPL5110 sees the DONE edge and keeps power off until its next cycle.
  digitalWrite(DONE_PIN, HIGH);
  delay(1000);
}

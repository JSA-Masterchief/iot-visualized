// Print the Grove switch (P) state on D2 when it changes.
// The wiki wires the switch's yellow lead to D2 and gives 3.3 V / 5 V as the operating voltage.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int SWITCH_PIN = 2;
int last = -1;

void setup() {
  pinMode(SWITCH_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int now = digitalRead(SWITCH_PIN);
  if (now != last) {
    Serial.println(now == HIGH ? "HIGH" : "LOW");
    last = now;
  }
  delay(20);
}

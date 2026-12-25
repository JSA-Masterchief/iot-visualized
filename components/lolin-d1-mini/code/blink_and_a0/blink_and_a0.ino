// Toggle the on-board LED (GPIO2) once a second and print the A0 reading.
// A0 takes at most 3.2 V on this board (product page). No library is used.

bool on = false;

void setup() {
  Serial.begin(115200);
  pinMode(2, OUTPUT);
}

void loop() {
  on = !on;
  digitalWrite(2, on ? HIGH : LOW);
  Serial.print("A0 = ");
  Serial.println(analogRead(A0));
  delay(1000);
}

// Toggle GPIO13 once a second and print the state. GPIO13 is a plain header pin on this board.
// Put an LED and a 220 Ohm resistor from GPIO13 to GND to see it blink. No library is used.

bool on = false;

void setup() {
  Serial.begin(115200);
  pinMode(13, OUTPUT);
}

void loop() {
  on = !on;
  digitalWrite(13, on ? HIGH : LOW);
  Serial.println(on ? "GPIO13 high" : "GPIO13 low");
  delay(1000);
}

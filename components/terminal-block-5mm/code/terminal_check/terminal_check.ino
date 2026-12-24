// A screw terminal is only a connection: use it with a sensor or a load.
// Wiring: pole 1 -> GND, pole 2 -> A0 (through a 10 kOhm resistor to 5V for a switch)

void setup() {
  Serial.begin(9600);
  pinMode(A0, INPUT);
}

void loop() {
  int v = analogRead(A0);
  Serial.println(v > 512 ? "closed to 5V" : "open or low");
  delay(300);
}

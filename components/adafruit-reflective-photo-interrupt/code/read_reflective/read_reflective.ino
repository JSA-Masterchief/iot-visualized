// Read the STEMMA reflective photo interrupt sensor (TCRT1000).
// The SIG pin is high when no IR light is reflected back, and drops toward 0V when something is in front of the sensor.
// Wiring: VIN -> 5V, GND -> GND, SIG -> D2.

const int PIN_SIG = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_SIG, INPUT);
}

void loop() {
  Serial.println(digitalRead(PIN_SIG) == LOW ? "object detected" : "nothing in front");
  delay(200);
}

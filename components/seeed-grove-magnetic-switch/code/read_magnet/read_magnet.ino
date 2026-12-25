// Grove magnetic switch (reed switch) on D2. The wiki: SIG is LOW normally and goes HIGH when a magnet is close.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). The on-board LED on pin 13 follows the switch.

const int MAGNET_PIN = 2;

void setup() {
  pinMode(MAGNET_PIN, INPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int state = digitalRead(MAGNET_PIN);
  digitalWrite(LED_BUILTIN, state);
  if (state == HIGH) {
    Serial.println("magnet near");
  } else {
    Serial.println("no magnet");
  }
  delay(200);
}

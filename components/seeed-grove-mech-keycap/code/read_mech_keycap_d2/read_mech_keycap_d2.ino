// Read the switch of the Grove mech keycap on D2 (SIG1, yellow lead) and print when it is pressed.
// The wiki: SIG1 goes HIGH when the key is pressed. The RGB LED is on SIG2 and needs a pixel library: not used here.
// Wiring: VCC -> 5V, GND -> GND, SIG1 -> D2 (SIG2 not connected in this sketch).
const int KEY_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(KEY_PIN, INPUT);
}

void loop() {
  if (digitalRead(KEY_PIN) == HIGH) {
    Serial.println("key pressed");
    delay(200);
  }
  delay(20);
}

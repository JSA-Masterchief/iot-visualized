// Read the Grove dual button: BTN1 on D2 (yellow lead) and BTN2 on D3 (white lead).
// The wiki: LOW when pressed, HIGH when released. The wiki does not say which cap is which lead: test them.
// Wiring: VCC -> 5V, GND -> GND, BTN1 -> D2, BTN2 -> D3.
const int BTN1_PIN = 2;
const int BTN2_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(BTN1_PIN, INPUT);
  pinMode(BTN2_PIN, INPUT);
}

void loop() {
  if (digitalRead(BTN1_PIN) == LOW) Serial.println("line on D2 pressed");
  if (digitalRead(BTN2_PIN) == LOW) Serial.println("line on D3 pressed");
  delay(100);
}

// Unit Dual Button: two-button check
// Reads both buttons and prints each level.
// Wiring: RED -> D2, BLUE -> D3
const int RED_BTN = 2;
const int BLUE_BTN = 3;

void setup() {
  pinMode(RED_BTN, INPUT);
  pinMode(BLUE_BTN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.print("red ");
  Serial.print(digitalRead(RED_BTN) == HIGH ? "HIGH" : "LOW");
  Serial.print("  blue ");
  Serial.println(digitalRead(BLUE_BTN) == HIGH ? "HIGH" : "LOW");
  delay(200);
}

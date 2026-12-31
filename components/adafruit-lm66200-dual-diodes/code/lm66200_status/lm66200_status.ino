// Read which supply the LM66200 chose: STATUS tells whether VIN1 or VIN2 is the selected supply.
// Wiring: VIN1 -> 5V, GND -> GND, ON -> D2 (low keeps the output enabled), STATUS -> D3.
// Pull ON high to disable the output completely.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  digitalWrite(2, LOW);        // output enabled
  pinMode(3, INPUT_PULLUP);
}

void loop() {
  Serial.print("STATUS pin: ");
  Serial.println(digitalRead(3) ? "high" : "low");
  delay(1000);
}

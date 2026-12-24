// 4N35: pin 9 lights the LED side, pin 2 reads the isolated transistor side.
// Wiring: D9 -> 1 kOhm -> A (pin 1); C (pin 2) -> GND
//         collector (pin 5) -> D2 (with INPUT_PULLUP); emitter (pin 4) -> GND
// (In a real isolated design the two sides would use separate grounds.)

void setup() {
  pinMode(9, OUTPUT);
  pinMode(2, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(9, HIGH);
  delay(5);
  Serial.print("LED on  -> output reads ");
  Serial.println(digitalRead(2));     // 0: transistor conducting
  digitalWrite(9, LOW);
  delay(5);
  Serial.print("LED off -> output reads ");
  Serial.println(digitalRead(2));     // 1: pulled up
  delay(1000);
}

// CD74HC4016: switch 1 connects 1Y and 1Z when 1E is HIGH. Switch 1 passes a digital level here.
// Wiring: 1E (pin 13) -> D2, 1Y (pin 1) -> D3, 1Z (pin 2) -> D4, 2E to 4E (pins 5, 6, 12) tied LOW,
// the other terminals (pins 3, 4, 8 to 11) left unconnected, VCC (pin 14) -> 5V, GND (pin 7) -> GND.
// Driving 1Y from D3 as an output and reading 1Z on D4 is only a demonstration of the switch.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
}

void loop() {
  digitalWrite(3, HIGH);
  digitalWrite(2, LOW);        // switch open
  delay(5);
  Serial.print("switch open: 1Z="); Serial.println(digitalRead(4));
  digitalWrite(2, HIGH);       // switch closed
  delay(5);
  Serial.print("switch closed: 1Z="); Serial.println(digitalRead(4));
  delay(2000);
}

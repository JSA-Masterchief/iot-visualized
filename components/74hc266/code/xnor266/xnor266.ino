// 74HC266: gate 1 is an open-drain XNOR. The Uno's internal pull-up on D4 gives the HIGH level.
// Pin reads HIGH when the inputs are equal and LOW when they differ.
// Wiring: 1A (pin 1) -> D2, 1B (pin 2) -> D3, 1Y (pin 3) -> D4, 2A to 4B tied LOW, VCC -> 5V, GND -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT_PULLUP);
  for (int v = 0; v < 4; v++) {
    int a = (v >> 1) & 1;
    int b = v & 1;
    digitalWrite(2, a);
    digitalWrite(3, b);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print(" B="); Serial.print(b);
    Serial.print("  Y="); Serial.println(digitalRead(4));
  }
}

void loop() {}

// Read the LM392 comparator output on D2 and print whether the input on A1 is above ground.
// Wiring: OUTPUT A (pin 1) -> D2, IN A+ (pin 3) -> A1, IN A- (pin 2) tied to GND, V+ -> 5V, GND -> GND.
// Pin 7 (the op-amp output) is not used in this sketch.

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT);
}

void loop() {
  int level = digitalRead(2);
  Serial.println(level ? "A1 above ground (output high)" : "A1 below ground (output low)");
  delay(500);
}

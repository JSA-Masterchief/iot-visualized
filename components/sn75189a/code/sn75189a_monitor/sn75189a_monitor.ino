// SN75189A quad line receiver: report line 1 as a logic level.
// Watch receiver 1's output on D3. Its input is an RS-232 line on pin 1A (from an SN75188 or a PC port).
// Wiring: VCC -> 5V, GND -> GND, 1Y -> D3. The receiver output is inverted: a negative line reads HIGH.

const int RX_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(RX_PIN, INPUT);
}

void loop() {
  int level = digitalRead(RX_PIN);
  Serial.println(level ? "HIGH: line is negative (mark / idle)" : "LOW: line is positive (space)");
  delay(200);
}

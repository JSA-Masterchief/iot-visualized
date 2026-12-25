// 74LS74A, flip-flop 1: D on D2, clock on D3, Q on D4. Preset and clear are tied inactive (HIGH).
// Wiring: 1CLR -> 5V, 1D -> D2, 1CLK -> D3, 1PRE -> 5V, 1Q -> D4, 1QB unconnected.
// Second flip-flop: 2CLR, 2PRE -> 5V, 2CLK, 2D -> GND, outputs unconnected.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(3, LOW);
}

void pulse() {
  digitalWrite(3, HIGH);  // rising edge
  delay(5);
  digitalWrite(3, LOW);
  delay(5);
}

void loop() {
  digitalWrite(2, HIGH);
  pulse();
  Serial.print("D=1 after rising edge: Q="); Serial.println(digitalRead(4));
  digitalWrite(2, LOW);
  pulse();
  Serial.print("D=0 after rising edge: Q="); Serial.println(digitalRead(4));
  Serial.println();
  delay(1500);
}

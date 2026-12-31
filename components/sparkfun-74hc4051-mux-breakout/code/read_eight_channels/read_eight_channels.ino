// SparkFun 74HC4051 multiplexer: read eight analog signals on one pin, no library.
// Wiring: S0, S1, S2 -> D4, D5, D6, Z -> A0, VCC -> 5V, GND -> GND, E -> GND (enable is active low). VEE stays jumpered to ground.
// Put your signals on Y0 to Y7. S2 is the most significant select bit (guide).

const int S[3] = {4, 5, 6};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 3; i++) pinMode(S[i], OUTPUT);
}

void loop() {
  for (int ch = 0; ch < 8; ch++) {
    for (int b = 0; b < 3; b++) digitalWrite(S[b], (ch >> b) & 1);
    delayMicroseconds(50);        // let the switch settle
    Serial.print(analogRead(A0));
    Serial.print(ch < 7 ? ", " : "\n");
  }
  delay(500);
}

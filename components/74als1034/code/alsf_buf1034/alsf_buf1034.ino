// 74ALS1034 buffer: buffer 1 used
// Wiring: input -> D2, output -> D3, VCC -> 5V, GND -> GND.
// Buffer 1: input 1A = pin 1 (D2), output 1Y = pin 2 (D3). The other inputs are tied LOW.
const int IN_PIN = 2;
const int OUT_PIN = 3;

void setup() {
  Serial.begin(9600);
  pinMode(IN_PIN, OUTPUT);
  pinMode(OUT_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(IN_PIN, v);
    delay(5);
    Serial.print("in=");
    Serial.print(v);
    Serial.print(" out=");
    Serial.println(digitalRead(OUT_PIN));
  }
  Serial.println();
  delay(2000);
}

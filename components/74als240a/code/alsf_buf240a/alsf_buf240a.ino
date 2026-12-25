// 74ALS240A inverter: buffer 1Y1 used
// Wiring: input -> D2, output -> D3, VCC -> 5V, GND -> GND.
// Buffer 1Y1: input 1A1 = pin 2 (D2), output 1Y1 = pin 18 (D3). Enable 1OE is tied LOW; 2OE is tied HIGH (disabled).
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

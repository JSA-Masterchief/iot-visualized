// SN75179 loopback test. Wire Y to A and Z to B, then this sketch sends a 1 and a 0 and reads them back.
// D (pin 3) on D2, R (pin 2) on D3. VCC on 5 V, GND on GND.
const int DRV = 2;
const int RCV = 3;

void setup() {
  Serial.begin(9600);
  pinMode(DRV, OUTPUT);
  pinMode(RCV, INPUT);
}

void loop() {
  for (int v = 0; v < 2; v++) {
    digitalWrite(DRV, v);
    delay(5);
    Serial.print("sent ");
    Serial.print(v);
    Serial.print(" -> received ");
    Serial.println(digitalRead(RCV));
  }
  delay(500);
}

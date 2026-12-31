// Switch the DFR0095 infrared emitter on and off through D3.
// The wiki says HIGH opens the emission and LOW closes it. This sketch does not carry a 38 kHz code.
const int IR_PIN = 3;

void setup() {
  pinMode(IR_PIN, OUTPUT);
  digitalWrite(IR_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(IR_PIN, HIGH);
  Serial.println("emission open");
  delay(500);
  digitalWrite(IR_PIN, LOW);
  Serial.println("emission closed");
  delay(500);
}

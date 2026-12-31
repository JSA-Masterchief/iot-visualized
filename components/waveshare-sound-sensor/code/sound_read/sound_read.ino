// Read the analog and digital outputs of the module and print them.
// Library-free. Wiring: AOUT to A0 and DOUT to D2.
const int PIN_AOUT = A0;
const int PIN_DOUT = 2;
void setup() {
  Serial.begin(9600);
  pinMode(PIN_DOUT, INPUT);
}

void loop() {
  Serial.print("AOUT = ");
  Serial.print(analogRead(PIN_AOUT));
  Serial.print("  DOUT = ");
  Serial.println(digitalRead(PIN_DOUT));
  delay(500);
}

// Print the digital output (DOUT) of the module. Library-free. Wiring: DOUT to D2.
const int PIN_DOUT = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_DOUT, INPUT);
}

void loop() {
  Serial.print("DOUT = ");
  Serial.println(digitalRead(PIN_DOUT));
  delay(300);
}

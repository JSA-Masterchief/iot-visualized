// Unit Light: analog and digital read
// Reads both outputs: the digital signal on D2 and the analog level on A0.
// Wiring: DOUT -> D2, AOUT -> A0
const int DIG = 2;
const int ANA = A0;

void setup() {
  pinMode(DIG, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.print(digitalRead(DIG) == HIGH ? "digital HIGH" : "digital LOW");
  Serial.print("  analog ");
  Serial.println(analogRead(ANA));
  delay(300);
}

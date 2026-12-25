// Print the microphone levels
// Prints the analog level (A0) and the digital threshold output (D2) of the microphone unit.
// Wiring: Digital Output (yellow) -> D2, Analog Output (white) -> A0, plus 5V and GND.
// The digital output changes when the sound passes the threshold set by the 10 K pot on the unit.
const int DOUT = 2;
const int AOUT = A0;

void setup() {
  pinMode(DOUT, INPUT);
  Serial.begin(9600);
}

void loop() {
  int a = analogRead(AOUT);
  int d = digitalRead(DOUT);
  Serial.print("analog ");
  Serial.print(a);
  Serial.print("  digital ");
  Serial.println(d == HIGH ? "HIGH" : "LOW");
  delay(100);
}

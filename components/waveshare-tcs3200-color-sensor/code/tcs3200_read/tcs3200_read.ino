// Select the red filter (S2 low, S3 low) at 20% scaling (S0 high, S1 low) and print the output pulse width.
// Library-free. Wiring: S0 D4, S1 D5, S2 D6, S3 D7, OUT D8, LED D9 (the wiki's pin names).
const int S0 = 4, S1 = 5, S2 = 6, S3 = 7, OUT = 8, LED = 9;

void setup() {
  Serial.begin(9600);
  pinMode(S0, OUTPUT); pinMode(S1, OUTPUT); pinMode(S2, OUTPUT); pinMode(S3, OUTPUT);
  pinMode(LED, OUTPUT); pinMode(OUT, INPUT);
  digitalWrite(S0, HIGH); digitalWrite(S1, LOW);
  digitalWrite(S2, LOW); digitalWrite(S3, LOW);
  digitalWrite(LED, HIGH);
}

void loop() {
  Serial.print("red pulse (us) = ");
  Serial.println(pulseIn(OUT, LOW));
  delay(500);
}

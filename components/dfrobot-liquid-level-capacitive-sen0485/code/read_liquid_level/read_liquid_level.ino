// Read the SEN0485 output on D2. The wiki says the output is low when liquid is sensed.
void setup() {
  pinMode(2, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) == LOW ? "liquid" : "no liquid");
  delay(300);
}

// Read the two phototransistor outputs of the Grove optical rotary encoder (TCUT1600X01).
// The wiki's wiring table: white lead -> D6 (SIG1), yellow lead -> D5 (SIG2). 5V red, GND black.
// Outputs go low when a slot passes the gap. The wiki warns that they are not a clean 0 V.
const int SIG1_PIN = 6;
const int SIG2_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(SIG1_PIN, INPUT);
  pinMode(SIG2_PIN, INPUT);
}

void loop() {
  int a = digitalRead(SIG1_PIN);
  int b = digitalRead(SIG2_PIN);
  Serial.print("SIG1 (D6): ");
  Serial.print(a == LOW ? "blocked" : "open");
  Serial.print("   SIG2 (D5): ");
  Serial.println(b == LOW ? "blocked" : "open");
  delay(50);
}

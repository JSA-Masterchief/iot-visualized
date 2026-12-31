// Run motor A forward and back through IA1 (D5) and IA2 (D6) on the DRI0040.
// The wiki's specification table gives no PWM support, so the inputs are plain digital levels.
// No motor or VM supply is wired in the example: the sketch only shows the logic sequence.
const int IA1 = 5;
const int IA2 = 6;

void setup() {
  pinMode(IA1, OUTPUT);
  pinMode(IA2, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(IA1, HIGH);
  digitalWrite(IA2, LOW);
  Serial.println("A forward");
  delay(2000);
  digitalWrite(IA1, LOW);
  digitalWrite(IA2, HIGH);
  Serial.println("A reverse");
  delay(2000);
  digitalWrite(IA1, LOW);
  digitalWrite(IA2, LOW);
  Serial.println("A stop");
  delay(2000);
}

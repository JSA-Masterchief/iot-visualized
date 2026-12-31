// SparkFun AT42QT1010 capacitive touch: read the touch pad, no library.
// Wiring: VDD -> 5V, GND -> GND, OUT -> D2.
// OUT is high while the pad is touched and low otherwise.

const int TOUCH = 2;

void setup() {
  Serial.begin(9600);
  pinMode(TOUCH, INPUT);
}

void loop() {
  Serial.println(digitalRead(TOUCH) ? "touched" : "not touched");
  delay(200);
}

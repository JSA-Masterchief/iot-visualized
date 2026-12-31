// Line-sensor lamp on a Seeed XIAO RP2040. Line sensor SIG on D1, LED on D2.
// ON_LEVEL is the sensor level over a dark line; check yours and change it if needed.
const int LINE_PIN = 1;
const int LAMP_PIN = 2;
const int ON_LEVEL = HIGH;

void setup() {
  pinMode(LINE_PIN, INPUT);
  pinMode(LAMP_PIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  bool dark = digitalRead(LINE_PIN) == ON_LEVEL;
  digitalWrite(LAMP_PIN, dark ? HIGH : LOW);
  Serial.println(dark ? "line under sensor" : "paper");
  delay(50);
}

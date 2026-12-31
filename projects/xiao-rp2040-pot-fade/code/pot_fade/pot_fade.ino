// Potentiometer dimmer on a Seeed XIAO RP2040. Wiper on D0 (analog), LED on D6 (PWM).
const int POT_PIN = D0;
const int LAMP_PIN = D6;

void setup() {
  pinMode(LAMP_PIN, OUTPUT);
  analogReadResolution(10);      // 0 to 1023
  analogWriteRange(255);
  Serial.begin(115200);
}

void loop() {
  int raw = analogRead(POT_PIN);
  int bright = raw / 4;          // 0 to 255
  analogWrite(LAMP_PIN, bright);
  Serial.print("pot ");
  Serial.print(raw);
  Serial.print("  brightness ");
  Serial.println(bright);
  delay(50);
}

// 74HC4066: open and close switch 1 once a second.
// Wiring: 1C -> D2, 2C/3C/4C -> GND (unused switches stay open), VCC -> 5V, GND -> GND.
// To see it switch, wire a signal to 1A and an LED with a 220 Ohm resistor on 1B, then watch the LED.

const int CONTROL = 2;   // 1C

void setup() {
  pinMode(CONTROL, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CONTROL, HIGH);
  Serial.println("switch 1 closed");
  delay(1000);
  digitalWrite(CONTROL, LOW);
  Serial.println("switch 1 open");
  delay(1000);
}

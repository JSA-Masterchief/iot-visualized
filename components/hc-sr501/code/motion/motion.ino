// HC-SR501 on pin 2: light the onboard LED while motion is detected.
// Wiring: VCC -> 5V, OUT -> D2, GND -> GND

const int PIR = 2;
int last = LOW;

void setup() {
  pinMode(PIR, INPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
  Serial.println("warming up for 30 s...");
  delay(30000);                       // the sensor settles after power-up
  Serial.println("ready");
}

void loop() {
  int now = digitalRead(PIR);
  digitalWrite(LED_BUILTIN, now);
  if (now != last) {
    Serial.println(now == HIGH ? "motion" : "quiet");
    last = now;
  }
}

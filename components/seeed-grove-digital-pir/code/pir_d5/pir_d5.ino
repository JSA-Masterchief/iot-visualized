// Read the Grove digital PIR sensor on D5 and print motion when it goes HIGH.
// The wiki: HIGH on the sig pin means motion was seen. The output holds HIGH for a short time after motion.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D5.

const int PIR_PIN = 5;
int last = -1;

void setup() {
  pinMode(PIR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int now = digitalRead(PIR_PIN);
  if (now != last) {
    Serial.println(now == HIGH ? "motion" : "still");
    last = now;
  }
  delay(50);
}

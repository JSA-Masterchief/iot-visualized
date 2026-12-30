// Cupboard door alarm: learns the dark level after power-up, then beeps when the light level jumps.
// Wiring: light sensor VCC -> 5V, GND -> GND_1, SIG -> A0
//         buzzer SIG -> D6, VCC -> 5V, GND -> GND_2

const int LIGHT = A0;
const int BEEP = 6;
const int JUMP = 120;           // how far the reading must move from the baseline
int baseline = 0;

void setup() {
  Serial.begin(9600);
  delay(5000);                  // time to close the door
  long sum = 0;
  for (int i = 0; i < 20; i++) {
    sum += analogRead(LIGHT);
    delay(50);
  }
  baseline = sum / 20;
  Serial.print("armed at ");
  Serial.println(baseline);
}

void loop() {
  int now = analogRead(LIGHT);
  if (abs(now - baseline) > JUMP) {
    Serial.println("door opened");
    for (int i = 0; i < 5; i++) {
      tone(BEEP, 2300, 300);
      delay(500);
    }
    baseline = now;              // re-arm at the new level
  }
  delay(100);
}

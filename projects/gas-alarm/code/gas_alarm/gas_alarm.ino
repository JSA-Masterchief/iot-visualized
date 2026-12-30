// Gas level alarm: learns a clean-air baseline for 60 seconds, then alarms above baseline + MARGIN.
// Wiring: MQ-2 SIG -> A0, VCC -> 5V, GND -> GND_1
//         buzzer SIG -> D6, VCC -> 5V, GND -> GND_2
//         LED anode -> 220 Ohm -> D9, cathode -> GND_3
// Learning build only: not a safety device, and the readings are not ppm.

const int GAS = A0;
const int BEEP = 6;
const int LIGHT = 9;
const int MARGIN = 80;          // alarm this far above the baseline (tune it)
int baseline = 0;

void setup() {
  pinMode(LIGHT, OUTPUT);
  Serial.begin(9600);
  long sum = 0;
  for (int i = 0; i < 60; i++) {    // 60 seconds in clean air
    sum += analogRead(GAS);
    delay(1000);
  }
  baseline = sum / 60;
  Serial.print("baseline ");
  Serial.println(baseline);
}

void loop() {
  int raw = analogRead(GAS);
  bool alarm = raw > baseline + MARGIN;
  digitalWrite(LIGHT, alarm);
  if (alarm) {
    tone(BEEP, 2300, 200);
  } else {
    noTone(BEEP);
  }
  Serial.println(raw);
  delay(500);
}

// Six-window light map: a CD74HC4067 connects each LDR divider to A0 in turn and the Serial Monitor draws bars.
// Wiring: 4067 S0..S3 -> D2..D5, COM -> A0, E -> GND_1, GND -> GND_2, VCC -> 5V
//         each LDR: L1 -> 5V, L2 -> channel I0..I5, and 10 kOhm from that L2 lead to GND_1
// Libraries: none

const int SEL_PINS[4] = {2, 3, 4, 5};   // S0 (lowest bit) to S3
const int WINDOWS = 6;

void selectChannel(int ch) {
  for (int bit = 0; bit < 4; bit++) {
    digitalWrite(SEL_PINS[bit], (ch >> bit) & 1);
  }
  delayMicroseconds(20);                // let the switch settle
}

void setup() {
  Serial.begin(9600);
  for (int bit = 0; bit < 4; bit++) {
    pinMode(SEL_PINS[bit], OUTPUT);
  }
}

void loop() {
  for (int w = 0; w < WINDOWS; w++) {
    selectChannel(w);
    int light = analogRead(A0);         // higher = brighter
    int bars = map(light, 0, 1023, 0, 20);

    Serial.print("window ");
    Serial.print(w);
    Serial.print(" ");
    for (int i = 0; i < bars; i++) Serial.print('#');
    Serial.print(" ");
    Serial.println(light);
  }
  Serial.println();
  delay(1000);
}

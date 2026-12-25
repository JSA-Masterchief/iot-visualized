// Grove dust sensor on D8. The wiki's method: add up the LOW time of the output over 30 seconds and turn it into a ratio.
// The concentration curve is the wiki's own fit to the datasheet curve (its unit is the one the wiki gives).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D8 (NC not used).

const int DUST_PIN = 8;
const unsigned long SAMPLE_MS = 30000;

unsigned long lowPulseTime = 0;
unsigned long startTime = 0;

void setup() {
  pinMode(DUST_PIN, INPUT);
  Serial.begin(9600);
  startTime = millis();
}

void loop() {
  unsigned long duration = pulseIn(DUST_PIN, LOW);
  lowPulseTime += duration;

  if (millis() - startTime > SAMPLE_MS) {
    float ratio = lowPulseTime / (SAMPLE_MS * 10.0);   // percent of the 30 s window spent LOW
    float concentration = 1.1 * pow(ratio, 3) - 3.8 * pow(ratio, 2) + 520 * ratio + 0.62;
    Serial.print(lowPulseTime);
    Serial.print(",");
    Serial.print(ratio);
    Serial.print(",");
    Serial.println(concentration);
    lowPulseTime = 0;
    startTime = millis();
  }
}

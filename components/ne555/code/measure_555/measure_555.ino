// Measure the frequency of a 555 running in astable mode.
// Wiring: 555 OUT (pin 3) -> D2; 555 GND -> GND; 555 VCC -> 5V

const int IN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(IN, INPUT);
}

void loop() {
  unsigned long high = pulseIn(IN, HIGH, 1000000UL);
  unsigned long low = pulseIn(IN, LOW, 1000000UL);
  if (high && low) {
    float hz = 1e6 / (high + low);
    Serial.print(hz, 1);
    Serial.print(" Hz, duty ");
    Serial.print(100.0 * high / (high + low), 0);
    Serial.println(" %");
  } else {
    Serial.println("no signal");
  }
  delay(500);
}

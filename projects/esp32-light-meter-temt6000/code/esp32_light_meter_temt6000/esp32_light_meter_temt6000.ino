// Light meter: a TEMT6000 on GPIO35 (ADC1). Its emitter is wired to GPIO35 and to GND through 10 kOhm,
// and its collector goes to 3V3. More light gives a higher voltage on GPIO35.
// The bar is scaled to 3300 mV, the top of the supply.
const int LIGHT_PIN = 35;
const int BAR_WIDTH = 30;

void setup() {
  Serial.begin(115200);
}

void loop() {
  int mv = analogReadMilliVolts(LIGHT_PIN);
  int bars = map(constrain(mv, 0, 3300), 0, 3300, 0, BAR_WIDTH);

  Serial.print(mv);
  Serial.print(" mV  ");
  for (int i = 0; i < bars; i++) Serial.print('#');
  Serial.println();
  delay(300);
}

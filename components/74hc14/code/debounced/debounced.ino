// A button debounced in hardware: button -> RC filter -> 74HC14 -> D2. No software debounce needed.
// Wiring: 5V -> 10 kOhm -> node -> button -> GND; node -> 100 nF -> GND; node -> 1A; 1Y -> D2

volatile unsigned long presses = 0;
void onPress() { presses++; }

void setup() {
  pinMode(2, INPUT);
  attachInterrupt(digitalPinToInterrupt(2), onPress, RISING);   // the inverter makes a press a rising edge
  Serial.begin(9600);
}

void loop() {
  static unsigned long last = 0;
  if (presses != last) { last = presses; Serial.println(presses); }
}

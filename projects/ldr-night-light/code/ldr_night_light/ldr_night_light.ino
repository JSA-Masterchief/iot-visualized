// Night light: the LED on D9 turns on when the Grove light sensor on A0 reads dark.
// Wiring: light sensor VCC -> 5V, GND -> GND_1, SIG -> A0
//         LED anode -> 220 Ohm -> D9, cathode -> GND_2
// The module's wiki gives no scale. Set DARK_LEVEL between your bright and dark readings.
// If the LED is on in bright light, your module reads the other way: change < to >.

const int LIGHT_PIN = A0;
const int LED_PIN = 9;
const int DARK_LEVEL = 512;     // placeholder: set this between your two readings

void setup() {
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int value = analogRead(LIGHT_PIN);
  bool dark = value < DARK_LEVEL;
  digitalWrite(LED_PIN, dark ? HIGH : LOW);

  Serial.print("light ");
  Serial.print(value);
  Serial.println(dark ? "  dark, lamp on" : "  bright, lamp off");
  delay(300);
}

// Blink an LED on GPIO 1 and count the cycles on the serial monitor.
// Wiring: LED anode through a 220 ohm resistor to GPIO 1, LED cathode to GND.
// Board-level: GPIO 1 is the pad marked IO1 (D1) on the pinout card.
const int LED_PIN = 1;
int cycle = 0;

void setup() {
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
  cycle++;
  Serial.print("cycle ");
  Serial.println(cycle);
}

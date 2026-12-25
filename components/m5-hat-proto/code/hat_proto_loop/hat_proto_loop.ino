// Hat Proto: sets G26 high and low once a second and prints the level read on G36.
// Board: any ESP32 with the esp32:esp32:esp32 core. Wiring: HAT G26 to GPIO 26, HAT G36 to GPIO 36 (input only).
// Join the Hat's G26 and G36 holes with a jumper wire to see the reading follow the output.
const int OUT_PIN = 26;
const int IN_PIN = 36;
bool level = false;

void setup() {
  Serial.begin(115200);
  pinMode(OUT_PIN, OUTPUT);
  pinMode(IN_PIN, INPUT);
}

void loop() {
  level = !level;
  digitalWrite(OUT_PIN, level ? HIGH : LOW);
  delay(50);
  Serial.print("G26 out ");
  Serial.print(level ? "HIGH" : "LOW");
  Serial.print("   G36 read ");
  Serial.println(digitalRead(IN_PIN) ? "HIGH" : "LOW");
  delay(950);
}

// Read the Grove digital distance interrupter (GP2Y0D805Z0F, trigger 0.5 to 5 cm) on D2.
// The wiki: digital output, trigger range 0.5 cm to 5 cm, working voltage 3.3 V / 5 V.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
const int GP_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(GP_PIN, INPUT);
}

void loop() {
  Serial.println(digitalRead(GP_PIN) == HIGH ? "object in range" : "clear");
  delay(200);
}

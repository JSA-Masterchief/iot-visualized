// @TITLE@
// Half-duplex RS-485: drive the bus for half a second, release it, then read R.
// Wiring: D -> D2, DE -> D3, R -> D4, RE tied to GND (receiver always on), VCC -> 5V, GND -> GND.
// A and B go to the bus pair. With one node on the bus you only read back your own signal; a second node is needed
// to see a message from another device.

const int D_PIN = 2;
const int DE_PIN = 3;
const int R_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(D_PIN, OUTPUT);
  pinMode(DE_PIN, OUTPUT);
  pinMode(R_PIN, INPUT);
  digitalWrite(DE_PIN, LOW);           // driver off: bus released
}

void loop() {
  for (int level = 0; level < 2; level++) {
    digitalWrite(D_PIN, level);
    digitalWrite(DE_PIN, HIGH);        // driver on: A and B carry the level
    delay(500);
    digitalWrite(DE_PIN, LOW);         // driver off: bus released
    delay(10);
    Serial.print("sent ");
    Serial.print(level);
    Serial.print(", R reads ");
    Serial.println(digitalRead(R_PIN));
    delay(500);
  }
}

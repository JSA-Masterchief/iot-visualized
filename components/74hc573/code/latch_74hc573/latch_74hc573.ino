// 74HC573: hold the outputs with LE closed. This sketch shows the wiring; check the latch level in the function table.
// Wiring: OE (1) -> GND, LE (11) <- D2, 1D (2) <- D3, 1Q (19) -> A0 (read), VCC (20) -> 5V, GND (10) -> GND.

const int LE_PIN = 2;
const int D1_PIN = 3;

void setup() {
  pinMode(LE_PIN, OUTPUT);
  pinMode(D1_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(D1_PIN, HIGH);
  digitalWrite(LE_PIN, HIGH);            // whichever level the function table calls transparent
  delay(5);
  digitalWrite(LE_PIN, LOW);             // latch closes: outputs keep their value
  delay(5);
  digitalWrite(D1_PIN, LOW);             // input changes; the held output must not follow
  delay(1000);
  Serial.println("held value on 1Q should stay HIGH while LE is closed");
}

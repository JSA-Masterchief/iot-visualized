// Read raw 24-bit counts from the HX711 (channel A, gain 128). Library-free: two digital pins.
// Wiring: VIN -> 5V, GND -> GND, SCK -> D3, DATA -> D2, bridge wires on A+ / A- / E+ / E-.
// Raw counts only: you tare and scale them yourself.

const int PIN_DATA = 2;
const int PIN_SCK = 3;

long readRaw() {
  while (digitalRead(PIN_DATA) == HIGH) {}   // low when a conversion is ready
  long v = 0;
  for (int i = 0; i < 24; i++) {
    digitalWrite(PIN_SCK, HIGH);
    delayMicroseconds(1);
    v = (v << 1) | digitalRead(PIN_DATA);
    digitalWrite(PIN_SCK, LOW);
    delayMicroseconds(1);
  }
  digitalWrite(PIN_SCK, HIGH);               // 25th pulse selects channel A, gain 128 for the next reading
  delayMicroseconds(1);
  digitalWrite(PIN_SCK, LOW);
  if (v & 0x800000L) v |= 0xFF000000L;       // sign extend
  return v;
}

void setup() {
  Serial.begin(9600);
  pinMode(PIN_DATA, INPUT);
  pinMode(PIN_SCK, OUTPUT);
  digitalWrite(PIN_SCK, LOW);
}

void loop() {
  Serial.println(readRaw());
  delay(200);
}

// HX711 on the Uno: DOUT on D2, PD_SCK on D3. Bit-banged read of channel A at gain 128 (25th pulse).
const int DOUT_PIN = 2;
const int SCK_PIN = 3;

long readRaw() {
  while (digitalRead(DOUT_PIN) == HIGH) {}   // DOUT goes low when a result is ready
  long value = 0;
  for (int i = 0; i < 24; i++) {
    digitalWrite(SCK_PIN, HIGH);
    delayMicroseconds(1);
    value = (value << 1) | digitalRead(DOUT_PIN);
    digitalWrite(SCK_PIN, LOW);
    delayMicroseconds(1);
  }
  digitalWrite(SCK_PIN, HIGH);               // 25th pulse: next conversion is channel A, gain 128
  delayMicroseconds(1);
  digitalWrite(SCK_PIN, LOW);
  if (value & 0x800000) value |= 0xFF000000; // sign-extend the 24-bit two's complement value
  return value;
}

void setup() {
  Serial.begin(9600);
  pinMode(DOUT_PIN, INPUT);
  pinMode(SCK_PIN, OUTPUT);
  digitalWrite(SCK_PIN, LOW);
}

void loop() {
  Serial.println(readRaw());
  delay(200);
}

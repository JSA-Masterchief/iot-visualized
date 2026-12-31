// Unit Weight (HX711): reads 24-bit raw counts from channel A, bit by bit, with no library.
// The docs say all control signals are driven by pins, with no registers. The docs name the pins CLK and DAT:
// CLK is the clock this board drives, DAT is the data the chip sends back (the HX711's SCK and DOUT).
// The 25th clock pulse selects channel A at gain 128 (HX711 datasheet; the docs page does not list the pulse count).
// Wiring: Grove black to GND, red to 5V, yellow (CLK) to D3, white (DAT) to D4.
const int CLK_PIN = 3;
const int DAT_PIN = 4;

long readRaw() {
  while (digitalRead(DAT_PIN) == HIGH) {}      // wait until the chip has a new reading
  long value = 0;
  for (int i = 0; i < 24; i++) {
    digitalWrite(CLK_PIN, HIGH);
    delayMicroseconds(2);
    value = (value << 1) | digitalRead(DAT_PIN);
    digitalWrite(CLK_PIN, LOW);
    delayMicroseconds(2);
  }
  digitalWrite(CLK_PIN, HIGH);                 // 25th pulse: channel A, gain 128
  delayMicroseconds(2);
  digitalWrite(CLK_PIN, LOW);
  delayMicroseconds(2);
  if (value & 0x800000L) value -= 0x1000000L;  // 24-bit two's complement
  return value;
}

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(DAT_PIN, INPUT);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  Serial.print("raw ");
  Serial.println(readRaw());
  delay(500);
}

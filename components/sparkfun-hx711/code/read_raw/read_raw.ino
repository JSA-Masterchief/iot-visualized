// SparkFun HX711: read the raw 24-bit load cell value with no library.
// Wiring: VDD -> 5V, VCC -> 5V, GND -> GND, DAT -> D3, CLK -> D2
// The HX711 pulls DAT low when a reading is ready. 24 clock pulses shift it out (MSB first);
// a 25th pulse selects channel A, gain 128 for the next reading (datasheet, table 3).

const int DAT = 3;
const int CLK = 2;

long readHX711() {
  while (digitalRead(DAT) == HIGH) { }      // wait for data ready
  long v = 0;
  noInterrupts();                           // CLK must not stay high > 60 us (that powers it down)
  for (int i = 0; i < 24; i++) {
    digitalWrite(CLK, HIGH);
    delayMicroseconds(1);
    v = (v << 1) | digitalRead(DAT);
    digitalWrite(CLK, LOW);
    delayMicroseconds(1);
  }
  digitalWrite(CLK, HIGH);                  // 25th pulse: channel A, gain 128
  delayMicroseconds(1);
  digitalWrite(CLK, LOW);
  interrupts();
  if (v & 0x800000) v |= 0xFF000000;        // sign-extend the 24-bit two's complement value
  return v;
}

long zero = 0;

void setup() {
  Serial.begin(9600);
  pinMode(DAT, INPUT);
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, LOW);
  zero = readHX711();                       // tare: whatever is on the scale now counts as zero
}

void loop() {
  long raw = readHX711();
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("   minus tare ");
  Serial.println(raw - zero);               // divide by your own calibration factor to get grams
  delay(200);
}

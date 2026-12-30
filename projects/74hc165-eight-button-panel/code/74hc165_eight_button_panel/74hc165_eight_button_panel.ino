// Eight buttons on three wires: a 74HC165 shifts the states of inputs A to H into the Uno, one bit at a time.
// Wiring: 74HC165 SH/LD -> D8, CLK -> D12, QH -> D11, CLK INH and SER -> GND_1, VCC -> 5V, GND -> GND_2
//         buttons: leg 1a -> GND_1, diagonal leg 2b -> input A..H; each input has a 10 kOhm pull-up to 5V
// Libraries: none

const int LOAD_PIN = 8;                 // SH/LD: low loads the inputs, high lets the bits shift out
const int CLOCK_PIN = 12;
const int DATA_PIN = 11;                // QH

uint8_t readButtons() {
  digitalWrite(LOAD_PIN, LOW);
  delayMicroseconds(5);
  digitalWrite(LOAD_PIN, HIGH);
  uint8_t value = 0;
  for (int i = 0; i < 8; i++) {
    value = (value << 1) | digitalRead(DATA_PIN);   // first bit read is input H
    digitalWrite(CLOCK_PIN, HIGH);
    delayMicroseconds(5);
    digitalWrite(CLOCK_PIN, LOW);
    delayMicroseconds(5);
  }
  return ~value;                         // a pressed button pulls its input low, so invert: 1 = pressed; bit 0 = A, bit 7 = H
}

void setup() {
  Serial.begin(9600);
  pinMode(LOAD_PIN, OUTPUT);
  pinMode(CLOCK_PIN, OUTPUT);
  pinMode(DATA_PIN, INPUT);
  digitalWrite(LOAD_PIN, HIGH);
  digitalWrite(CLOCK_PIN, LOW);
}

void loop() {
  static uint8_t lastValue = 0;
  uint8_t value = readButtons();
  if (value != lastValue) {
    Serial.print("down: ");
    for (int i = 0; i < 8; i++) {
      if (value & (1 << i)) {
        Serial.print((char)('A' + i));
        Serial.print(" ");
      }
    }
    Serial.println();
    lastValue = value;
  }
  delay(20);
}

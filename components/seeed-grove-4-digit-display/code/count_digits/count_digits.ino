// Show 0000 to 9999 on a Grove 4-digit display (TM1637), with no library: two digital pins.
// Wiring: VCC -> 5V, GND -> GND, DIO -> D3, CLK -> D2 (the pins the Seeed wiki uses).
// The TM1637 is not I2C, so DIO and CLK can be any two digital pins.

const int CLK_PIN = 2;
const int DIO_PIN = 3;

// Segment patterns for 0 to 9 (bit 0 = segment a, bit 6 = segment g).
const uint8_t DIGIT[10] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};

void bitDelay() {
  delayMicroseconds(5);
}

void tmStart() {
  digitalWrite(CLK_PIN, HIGH);
  digitalWrite(DIO_PIN, HIGH);
  bitDelay();
  digitalWrite(DIO_PIN, LOW);     // DIO falls while CLK is high: start
  bitDelay();
  digitalWrite(CLK_PIN, LOW);
}

void tmStop() {
  digitalWrite(CLK_PIN, LOW);
  digitalWrite(DIO_PIN, LOW);
  bitDelay();
  digitalWrite(CLK_PIN, HIGH);
  bitDelay();
  digitalWrite(DIO_PIN, HIGH);    // DIO rises while CLK is high: stop
  bitDelay();
}

void tmWriteByte(uint8_t b) {
  for (uint8_t i = 0; i < 8; i++) {       // least significant bit first
    digitalWrite(CLK_PIN, LOW);
    digitalWrite(DIO_PIN, (b >> i) & 1);
    bitDelay();
    digitalWrite(CLK_PIN, HIGH);
    bitDelay();
  }
  // ninth clock: the chip pulls DIO low to acknowledge, so release the line and clock once
  digitalWrite(CLK_PIN, LOW);
  pinMode(DIO_PIN, INPUT);
  bitDelay();
  digitalWrite(CLK_PIN, HIGH);
  bitDelay();
  digitalWrite(CLK_PIN, LOW);
  pinMode(DIO_PIN, OUTPUT);
}

void showDigits(const uint8_t* d) {
  tmStart(); tmWriteByte(0x40); tmStop();      // data command: write, auto address increment
  tmStart(); tmWriteByte(0xC0);                // start at digit 0
  for (uint8_t i = 0; i < 4; i++) tmWriteByte(d[i]);
  tmStop();
  tmStart(); tmWriteByte(0x88 | 3); tmStop();  // display on, brightness 3 of 7
}

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(DIO_PIN, OUTPUT);
  digitalWrite(CLK_PIN, HIGH);
  digitalWrite(DIO_PIN, HIGH);
}

void loop() {
  for (int n = 0; n < 10000; n++) {
    uint8_t d[4] = {DIGIT[n / 1000], DIGIT[(n / 100) % 10], DIGIT[(n / 10) % 10], DIGIT[n % 10]};
    showDigits(d);
    delay(200);
  }
}

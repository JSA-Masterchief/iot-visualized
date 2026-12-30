// TM1637: show the digits 1 2 3 4 on a common-anode 4-digit 7-segment display.
// The chip has a 2-wire interface that looks like I2C but has no address (datasheet "Interface interpretation"):
// a start condition, then command bytes, each followed by an ACK from the chip, and a stop condition.
// Commands: 0x40 = auto address increment, 0xC0 = start address (GRID1), 0x88 = display on, brightness 0.
// Wiring: CLK -> D2, DIO -> D3, VDD -> 5V, GND -> GND, segments SEG1..SEG7 and GRID1..GRID4 to the display.

const int CLK = 2;
const int DIO = 3;
const byte DIGITS[] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};   // segments a..g in bits 0..6

void bitDelay() { delayMicroseconds(5); }

void start() { pinMode(DIO, OUTPUT); digitalWrite(DIO, LOW); bitDelay(); }
void stop() {
  pinMode(DIO, OUTPUT); digitalWrite(DIO, LOW); bitDelay();
  digitalWrite(CLK, HIGH); bitDelay();
  pinMode(DIO, INPUT); bitDelay();            // DIO rises through its pull-up: stop condition
}

void writeByte(byte b) {
  for (int i = 0; i < 8; i++) {               // data is sent LSB first
    digitalWrite(CLK, LOW);
    pinMode(DIO, (b & 1) ? INPUT : OUTPUT);   // release for 1, drive low for 0 (open drain style)
    if (!(b & 1)) digitalWrite(DIO, LOW);
    bitDelay();
    digitalWrite(CLK, HIGH); bitDelay();
    b >>= 1;
  }
  digitalWrite(CLK, LOW);                     // 8th clock falling edge: the chip pulls DIO low for the ACK
  pinMode(DIO, INPUT); bitDelay();
  digitalWrite(CLK, HIGH); bitDelay();
  digitalWrite(CLK, LOW);
}

void setup() {
  pinMode(CLK, OUTPUT);
  digitalWrite(CLK, HIGH);
  start(); writeByte(0x40); stop();                       // data command: auto increment
  start(); writeByte(0xC0);                               // address command: GRID1
  for (int i = 1; i <= 4; i++) writeByte(DIGITS[i]);      // 1 2 3 4
  stop();
  start(); writeByte(0x88); stop();                       // display control: on, lowest brightness
}

void loop() {}

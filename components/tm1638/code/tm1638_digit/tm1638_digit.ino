// TM1638: light all segments of the first digit using the 3-wire interface (CLK, DIO, STB).
// STB low starts an instruction; bytes are sent LSB first on the rising edge of CLK (datasheet pin functions).
// 0x40 = write data with auto increment, 0xC0 = start address 00H, 0x88 = display on at the lowest brightness.
// Wiring: STB -> D4, CLK -> D3, DIO -> D2, both VDD -> 5V, both GND -> GND.

const int STB = 4;
const int CLK = 3;
const int DIO = 2;

void sendByte(byte b) {
  for (int i = 0; i < 8; i++) {
    digitalWrite(CLK, LOW);
    digitalWrite(DIO, b & 1);
    digitalWrite(CLK, HIGH);
    b >>= 1;
  }
}

void command(byte c) {
  digitalWrite(STB, LOW);
  sendByte(c);
  digitalWrite(STB, HIGH);
}

void setup() {
  pinMode(STB, OUTPUT);
  pinMode(CLK, OUTPUT);
  pinMode(DIO, OUTPUT);
  digitalWrite(STB, HIGH);
  command(0x40);                       // write data, auto address increment
  digitalWrite(STB, LOW);
  sendByte(0xC0);                      // start at address 00H
  for (int i = 0; i < 16; i++) sendByte(0xFF);   // all 16 register bytes on
  digitalWrite(STB, HIGH);
  command(0x88);                       // display on, brightness 0
}

void loop() {}

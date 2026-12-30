// TLC59711: set the red, green and blue groups of OUT0 with a bit-banged 224-bit frame.
// Frame (datasheet "Register and Data Latch Configuration"): 6-bit write command 100101b, then 5 function bits
// (OUTTMG, EXTGCK, TMGRST, DSPRPT, BLANK), 3 x 7 bits of global brightness (B, G, R), then twelve 16-bit grayscale
// values, OUTB3 first and OUTR0 last, most significant bit first. The chip latches after the clock stays idle.
// Wiring: SDTI -> D11, SCKI -> D13, VCC and VREG -> 5V, GND -> GND, a resistor from IREF to GND (24 kOhm = 2 mA, datasheet).

const int SDTI = 11;
const int SCKI = 13;

void sendBits(uint32_t value, int count) {
  for (int i = count - 1; i >= 0; i--) {
    digitalWrite(SDTI, (value >> i) & 1);
    digitalWrite(SCKI, HIGH);
    digitalWrite(SCKI, LOW);
  }
}

void setup() {
  pinMode(SDTI, OUTPUT);
  pinMode(SCKI, OUTPUT);
  uint16_t gs[12] = {0};            // gs[0] = OUTR0, gs[1] = OUTG0, gs[2] = OUTB0, gs[3] = OUTR1, ...
  gs[0] = 0xFFFF;                   // red channel of the first group full on
  gs[1] = 0x2000;                   // a little green
  sendBits(0x25, 6);                // write command
  sendBits(0b10110, 5);             // OUTTMG=1, EXTGCK=0, TMGRST=1, DSPRPT=1, BLANK=0
  sendBits(0x7F, 7);                // BC blue
  sendBits(0x7F, 7);                // BC green
  sendBits(0x7F, 7);                // BC red
  for (int i = 11; i >= 0; i--) sendBits(gs[i], 16);
  delay(1);                         // clock idle: the frame is latched
}

void loop() {}

// SparkFun ProDriver (TC78H670FTG): step a motor in clock-in mode, no library.
// Wiring: MODE2 (CLK) -> D2, MODE3 (CW-CCW) -> D3, STBY -> D4, EN -> D5, GND -> GND.
// Motor supply (VM) 3.3 V to 16 V from its own supply with a common ground. Set the current limit with the on-board pot first.
// The chip picks clock-in mode from the MODE pins when STBY is released: any state except all four LOW (datasheet section 7).
// MODE0 and MODE1 are pulled up on the board, so they are left alone here.

const int CLK = 2;
const int DIR = 3;
const int STBY = 4;
const int EN = 5;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(DIR, OUTPUT);
  pinMode(STBY, OUTPUT);
  pinMode(EN, OUTPUT);
  digitalWrite(STBY, LOW);        // standby: motor released
  digitalWrite(EN, LOW);
  digitalWrite(CLK, HIGH);        // MODE2 high, MODE3 high: not all low, so clock-in mode
  digitalWrite(DIR, HIGH);        // MODE3 is the direction pin in this mode: high = clockwise
  delay(10);
  digitalWrite(STBY, HIGH);       // release standby: the mode is read now
  delay(10);
  digitalWrite(EN, HIGH);         // motor outputs on
}

void step() {
  digitalWrite(CLK, LOW);
  delayMicroseconds(500);
  digitalWrite(CLK, HIGH);        // the rising edge moves the motor one step
  delayMicroseconds(500);
}

void loop() {
  digitalWrite(DIR, HIGH);
  for (int i = 0; i < 200; i++) step();
  delay(500);
  digitalWrite(DIR, LOW);
  for (int i = 0; i < 200; i++) step();
  delay(500);
}

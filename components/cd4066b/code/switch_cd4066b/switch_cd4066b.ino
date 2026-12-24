// CD4066B switch A: drive a signal onto SIG A (pin 1) and read it at SIG A (pin 2) on A0, with CONTROL A (pin 13) from D2.
// Wiring: SIG A (in/out, pin 1) -> D3, SIG A (out/in, pin 2) -> A0, CONTROL A (pin 13) -> D2,
//         CONTROL B/C/D (pins 5, 6, 12) -> GND (kept open), VDD (pin 14) -> 5V, VSS (pin 7) -> GND.
// With the control HIGH the switch is closed, so A0 follows D3. With the control LOW the switch is open.

const int SIG_PIN = 3;     // drives SIG A
const int CTRL_PIN = 2;    // CONTROL A

void setup() {
  pinMode(SIG_PIN, OUTPUT);
  pinMode(CTRL_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(SIG_PIN, HIGH);
  digitalWrite(CTRL_PIN, HIGH);          // closed
  delay(50);
  Serial.print("closed: A0=");
  Serial.println(analogRead(A0));        // near 1023
  digitalWrite(CTRL_PIN, LOW);           // open
  delay(50);
  Serial.print("open:   A0=");
  Serial.println(analogRead(A0));        // floats: not reliable
  delay(1000);
}

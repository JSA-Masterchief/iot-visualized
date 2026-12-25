// MAX3232 loopback test: the board sends "hello" out of its RS-232 side and reads it back.
// Wiring: VCC -> 5V, GND -> GND, T1IN -> D3 (SoftwareSerial TX), R1OUT -> D2 (SoftwareSerial RX).
// Join T1OUT to R1IN with a short wire, so the RS-232 output feeds the RS-232 input.
// SoftwareSerial is used so the test leaves the Uno's USB serial pins (D0 and D1) free.
// The built-in LED lights when the echo matches, so you do not need a serial monitor.

#include <SoftwareSerial.h>

SoftwareSerial link(2, 3);           // RX on D2 (from R1OUT), TX on D3 (to T1IN)
const char TEST[] = "hello";
const int LEN = 5;

void setup() {
  link.begin(9600);
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  while (link.available()) {
    link.read();                       // clear old bytes
  }
  link.print(TEST);                    // out on D3 -> T1IN -> T1OUT -> R1IN -> R1OUT -> D2
  delay(50);                           // 5 bytes at 9600 baud take about 5 ms
  char got[LEN];
  int n = 0;
  while (link.available() && n < LEN) {
    got[n++] = link.read();
  }
  bool ok = (n == LEN);
  for (int i = 0; i < LEN && ok; i++) {
    if (got[i] != TEST[i]) ok = false;
  }
  digitalWrite(LED_BUILTIN, ok ? HIGH : LOW);
  delay(500);
}

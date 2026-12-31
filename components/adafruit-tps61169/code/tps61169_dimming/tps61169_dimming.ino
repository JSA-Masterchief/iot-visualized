// Dim LEDs on the TPS61169 board with a fast PWM signal on its PWM pin.
// Wiring: VIN -> 5V, GND -> GND, PWM -> D9. LEDs (in series) go on the L+ and LED- pads or the CC Out terminal block.
// The guide recommends a PWM frequency of 5kHz to 100kHz: Timer1 is set to about 31kHz here (the default D9 PWM is only 490Hz).

const int PIN_PWM = 9;

void setup() {
  pinMode(PIN_PWM, OUTPUT);
  TCCR1B = (TCCR1B & 0xF8) | 0x01;     // Timer1 prescaler 1 -> about 31kHz PWM on D9 and D10
}

void loop() {
  for (int duty = 0; duty <= 255; duty += 5) {   // ramp the LED current up
    analogWrite(PIN_PWM, duty);
    delay(40);
  }
  for (int duty = 255; duty >= 0; duty -= 5) {   // and back down
    analogWrite(PIN_PWM, duty);
    delay(40);
  }
}

// Beep a piezo through the STEMMA Piezo Driver Amp: it needs a square wave on SIG, which tone() makes.
// Wiring: VIN -> 5V, GND -> GND, SIG -> D9. The piezo goes on the VO+ and VO- terminal block.
// At 5V power keep the gain at x2 or less (the x3 setting gives 15V out, above what the driver is specified for).

const int PIN_SIG = 9;

void setup() {
}

void loop() {
  tone(PIN_SIG, 2000);     // 2kHz square wave, inside the 20Hz to 300KHz input range
  delay(300);
  noTone(PIN_SIG);
  delay(700);
}

// Beep the buzzer once a second through D5 (GPIO14), the shield's default pin (page).
// The buzzer is switched by an S8050 transistor, driven through a 470 Ohm resistor (schematic).
// tone() makes a 2 kHz square wave for 300 ms. The page gives 1 kHz to 3 kHz as the frequency range.

void setup() {
  pinMode(D5, OUTPUT);
}

void loop() {
  tone(D5, 2000, 300);
  delay(1000);
}

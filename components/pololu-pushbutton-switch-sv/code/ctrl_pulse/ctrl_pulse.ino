// Turn the load on and off from the Uno through the CTRL pin of the Pololu pushbutton power switch.
// Wiring: switch GND -> Uno GND, CTRL -> D2. Power for the load goes to VIN, the switched supply leaves on VOUT.
// A high pulse on CTRL (above 1 V) turns the switch on, a low pulse turns it off. Leave the pin floating between pulses.

const int CTRL_PIN = 2;

void pulse(bool level) {
  pinMode(CTRL_PIN, OUTPUT);
  digitalWrite(CTRL_PIN, level);
  delay(50);
  pinMode(CTRL_PIN, INPUT);   // float again, as the product page asks
}

void setup() {
  pinMode(CTRL_PIN, INPUT);
}

void loop() {
  pulse(HIGH);    // switch on
  delay(5000);
  pulse(LOW);     // switch off
  delay(5000);
}

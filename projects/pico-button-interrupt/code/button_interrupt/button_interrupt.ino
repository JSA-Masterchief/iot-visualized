// A button on GP14 counts presses with an interrupt. Each press toggles the LED on GP15.
// Wiring: button leg 1a to GP14, leg 2b to GND. LED anode to GP15 through 220 Ohm, cathode to GND.
// GP14 uses the internal pull-up, so the pin reads HIGH until the button pulls it LOW.

const int BUTTON_PIN = 14;
const int LED_PIN = 15;
const unsigned long DEBOUNCE_MS = 30;   // ignore contact bounce for this long after a press

volatile unsigned long presses = 0;
volatile unsigned long lastPressMs = 0;

void onPress() {                        // runs when GP14 falls from HIGH to LOW
  unsigned long now = millis();
  if (now - lastPressMs > DEBOUNCE_MS) {
    presses++;
    lastPressMs = now;
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  attachInterrupt(BUTTON_PIN, onPress, FALLING);
}

void loop() {
  static unsigned long shown = 0;
  unsigned long n;

  noInterrupts();
  n = presses;
  interrupts();

  if (n != shown) {
    shown = n;
    bool on = (n % 2) == 1;
    digitalWrite(LED_PIN, on ? HIGH : LOW);
    Serial.print("press ");
    Serial.print(n);
    Serial.println(on ? "  LED on" : "  LED off");
  }
}

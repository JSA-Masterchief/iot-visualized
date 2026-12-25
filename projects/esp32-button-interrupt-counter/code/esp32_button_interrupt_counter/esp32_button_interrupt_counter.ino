// Interrupt button counter: a falling edge on GPIO17 sets a flag inside an interrupt.
// The main loop waits out the bounce, checks the button is still pressed, then counts the press
// and toggles the LED on GPIO25.
// Wiring: button between GPIO17 and GND (internal pull-up). LED anode to GPIO25 through 220 Ohm, cathode to GND.
const int BUTTON_PIN = 17;
const int LED_PIN = 25;

volatile bool pressSeen = false;
int pressCount = 0;
bool ledOn = false;

void IRAM_ATTR onButtonFall() {
  pressSeen = true;
}

void setup() {
  Serial.begin(115200);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  attachInterrupt(digitalPinToInterrupt(BUTTON_PIN), onButtonFall, FALLING);
}

void loop() {
  if (pressSeen) {
    pressSeen = false;
    delay(30);                                  // let the contacts settle
    if (digitalRead(BUTTON_PIN) == LOW) {       // still pressed: a real press
      pressCount++;
      ledOn = !ledOn;
      digitalWrite(LED_PIN, ledOn ? HIGH : LOW);
      Serial.print("Press ");
      Serial.println(pressCount);
    }
  }
}

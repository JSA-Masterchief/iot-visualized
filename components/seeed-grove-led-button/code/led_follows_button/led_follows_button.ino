// Light the LED in the Grove LED button while the button is pressed.
// The wiki: SIG2 (white) reads the button, and SIG1 (yellow) drives the LED.
// Wiring: VCC -> 5V, GND -> GND, SIG2 -> D2 (button in), SIG1 -> D3 (LED out).

const int BUTTON_PIN = 2;
const int LED_PIN = 3;

void setup() {
  pinMode(BUTTON_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int pressed = digitalRead(BUTTON_PIN);
  digitalWrite(LED_PIN, pressed == HIGH ? HIGH : LOW);
  Serial.println(pressed == HIGH ? "pressed" : "released");
  delay(50);
}

// Grove button on D2: print when it is pressed and when it is released.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
// The wiki: the button outputs HIGH while pressed and LOW when released.

const int BUTTON_PIN = 2;
int last = LOW;

void setup() {
  pinMode(BUTTON_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int now = digitalRead(BUTTON_PIN);
  if (now != last) {
    Serial.println(now == HIGH ? "pressed" : "released");
    last = now;
    delay(20);                     // short debounce
  }
}

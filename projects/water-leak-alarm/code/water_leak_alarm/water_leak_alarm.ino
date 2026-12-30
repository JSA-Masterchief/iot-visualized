// Water leak alarm: the sensor's output goes LOW when water bridges its bare wires.
// Wiring: water SIG -> D2, VCC -> 5V, GND -> GND_1
//         buzzer SIG -> D6, VCC -> 5V, GND -> GND_2

const int WATER = 2;
const int BEEP = 6;

void setup() {
  pinMode(WATER, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(WATER) == LOW) {
    Serial.println("LEAK");
    tone(BEEP, 2300, 300);
    delay(600);
  } else {
    noTone(BEEP);
    Serial.println("dry");
    delay(500);
  }
}

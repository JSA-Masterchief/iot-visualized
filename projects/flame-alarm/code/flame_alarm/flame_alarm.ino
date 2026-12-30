// Flame alarm: the flame sensor's output goes LOW when it sees a flame's infrared.
// Wiring: flame SIG -> D2, VCC -> 5V, GND -> GND_1
//         buzzer SIG -> D6, VCC -> 5V, GND -> GND_2
//         LED anode -> 220 Ohm -> D9, cathode -> GND_3
// Learning build only: not a certified fire alarm.

const int FLAME = 2;
const int BEEP = 6;
const int LIGHT = 9;

void setup() {
  pinMode(FLAME, INPUT);
  pinMode(LIGHT, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(FLAME) == LOW) {          // LOW means flame
    Serial.println("FLAME");
    digitalWrite(LIGHT, HIGH);
    tone(BEEP, 2300, 250);
    delay(250);
    digitalWrite(LIGHT, LOW);
    delay(250);
  } else {
    digitalWrite(LIGHT, LOW);
    noTone(BEEP);
    Serial.println("clear");
    delay(500);
  }
}

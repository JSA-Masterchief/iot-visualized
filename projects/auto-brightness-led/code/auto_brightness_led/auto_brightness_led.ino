// Automatic night lamp: the darker the room, the brighter the LED on D9.
// Wiring: LDR L1 -> 5V, L2 -> A0, and L2 -> GND_1 through 10 kOhm
//         LED anode -> 220 Ohm -> D9 (PWM), cathode -> GND_2

const int LDR = A0;
const int LAMP = 9;

void setup() {
  pinMode(LAMP, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int light = analogRead(LDR);                       // high in bright light, low in the dark
  int brightness = constrain(map(light, 100, 900, 255, 0), 0, 255);
  analogWrite(LAMP, brightness);
  Serial.print(light);
  Serial.print(" -> ");
  Serial.println(brightness);
  delay(50);
}

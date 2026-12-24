// Read an LM358 stage (for example a x11 non-inverting amplifier) on A0.
// Wiring: OUT1 -> A0, V+ -> 5V, GND -> GND; sensor -> IN1+; 100 kOhm OUT1 -> IN1-, 10 kOhm IN1- -> GND

const float GAIN = 1 + 100.0 / 10.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float vout = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("out ");
  Serial.print(vout, 3);
  Serial.print(" V  ->  sensor ");
  Serial.print(vout / GAIN * 1000.0, 1);
  Serial.println(" mV");
  delay(300);
}

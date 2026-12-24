// TMP36 on A0: the voltage is the temperature.
// Wiring: +Vs -> 5V, Vout -> A0, GND -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(A0);   // average out noise
  float volts = (sum / 16.0) * 5.0 / 1023.0;
  float c = (volts - 0.5) * 100.0;                        // 750 mV = 25 C, 10 mV per C
  Serial.print(volts, 3);
  Serial.print(" V  ->  ");
  Serial.print(c, 1);
  Serial.println(" C");
  delay(1000);
}

// LM335 on A0: the voltage across the sensor is 10 mV per kelvin.
// Wiring: + (cathode) -> A0 and through a 2.2 kOhm resistor to 5V, - (anode) -> GND, ADJ open.
// Note: the Uno's 5 V ADC reads the sensor voltage (about 2.98 V at 25 C) directly.

void setup() {
  Serial.begin(9600);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(A0);
  float volts = (sum / 16.0) * 5.0 / 1023.0;
  float kelvin = volts / 0.010;            // 10 mV per kelvin
  float celsius = kelvin - 273.15;
  Serial.print("sensor ");
  Serial.print(volts, 3);
  Serial.print(" V  ");
  Serial.print(celsius, 1);
  Serial.println(" C");
  delay(500);
}

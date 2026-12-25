// Chip temperature on the Raspberry Pi Pico W.
// analogReadTemp() reads the RP2040's built-in temperature sensor and returns degrees Celsius.
// Nothing is wired to the board.

void setup() {
  Serial.begin(115200);
}

void loop() {
  float celsius = analogReadTemp();
  float fahrenheit = celsius * 9.0 / 5.0 + 32.0;

  Serial.print("chip ");
  Serial.print(celsius, 1);
  Serial.print(" C  ");
  Serial.print(fahrenheit, 1);
  Serial.println(" F");
  delay(1000);
}

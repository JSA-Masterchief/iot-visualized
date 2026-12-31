// SparkFun A111 pulsed radar breakout: switch the sensor on and watch its interrupt line, no library.
// Wiring: VCCIO -> 5V (the board level-shifts 1.8 V to 5 V, product page), GND -> GND, ENABLE -> D3, INTERRUPT -> D2, SPI on D10 (CS), D11 (MOSI), D12 (MISO), D13 (SCLK).
// VIN is the board's supply input (it comes from the Raspberry Pi header's 5 V): power it from a 5 V supply that shares ground.
// Real radar data needs Acconeer's software (guide); this sketch only enables the chip and shows the interrupt line.

const int ENABLE = 3, INTR = 2;

void setup() {
  Serial.begin(9600);
  pinMode(ENABLE, OUTPUT);
  pinMode(INTR, INPUT);
  digitalWrite(ENABLE, HIGH);
}

void loop() {
  Serial.println(digitalRead(INTR) ? "interrupt high" : "interrupt low");
  delay(500);
}

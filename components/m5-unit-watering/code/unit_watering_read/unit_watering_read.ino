// Unit Watering: reads the capacitive soil moisture plate on A0 and prints the value.
// The docs do not say whether a higher or lower reading means wetter soil: measure dry and wet soil first.
// The pump is not switched in this sketch. The docs name the pump input PUMP_EN but not its polarity.
// Wiring: Grove black to GND, red to 5V, yellow (PUMP_EN) to D7, white (Analog Output) to A0.
const int PUMP_EN = 7;

void setup() {
  Serial.begin(9600);
  pinMode(PUMP_EN, OUTPUT);
  digitalWrite(PUMP_EN, LOW);   // pump off
}

void loop() {
  int moisture = analogRead(A0);
  Serial.print("soil reading ");
  Serial.println(moisture);
  delay(1000);
}

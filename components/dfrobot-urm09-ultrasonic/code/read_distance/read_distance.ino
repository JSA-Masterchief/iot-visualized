// Read the URM09 analog output on A1 and print the distance in cm.
// DFRobot's formula is distance (cm) = Vout (mV) * 520 / Vin (mV). The sensor runs from the Uno's 5 V pin here.
const float VIN_MV = 5000.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A1);
  float vout_mv = raw * VIN_MV / 1023.0;
  float distance_cm = vout_mv * 520.0 / VIN_MV;
  Serial.print("distance cm: ");
  Serial.println(distance_cm, 1);
  delay(200);
}

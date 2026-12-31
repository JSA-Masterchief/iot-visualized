// Read the SEN0223 conductivity switch on D2. The wiki gives a digital output with no level,
// so the sketch prints HIGH or LOW. Touch the clips to a conductive and a non-conductive object to test it.
const int SWITCH_PIN = 2;

void setup() {
  pinMode(SWITCH_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(SWITCH_PIN) == HIGH ? "HIGH" : "LOW");
  delay(200);
}

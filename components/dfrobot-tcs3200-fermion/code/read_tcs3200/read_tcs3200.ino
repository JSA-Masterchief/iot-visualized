// Count the TCS3200 output frequency for each photodiode filter setting.
// S0 high and S1 low select the output scaling the wiki lists as a selection input; the filter codes are set on S2 and S3.
// pulseIn times one high pulse of OUT, so the period (not the frequency) is printed here.
const int S0 = 4, S1 = 5, S2 = 6, S3 = 7, OUT_PIN = 8;

void setup() {
  pinMode(S0, OUTPUT);
  pinMode(S1, OUTPUT);
  pinMode(S2, OUTPUT);
  pinMode(S3, OUTPUT);
  pinMode(OUT_PIN, INPUT);
  digitalWrite(S0, HIGH);
  digitalWrite(S1, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int filter = 0; filter < 4; filter++) {
    digitalWrite(S2, (filter >> 1) & 1);
    digitalWrite(S3, filter & 1);
    delay(10);
    unsigned long period = pulseIn(OUT_PIN, HIGH, 100000);
    Serial.print("filter ");
    Serial.print(filter);
    Serial.print(" high pulse us ");
    Serial.println(period);
  }
  Serial.println("---");
  delay(1000);
}

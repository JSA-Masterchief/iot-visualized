// Count steps of the incremental encoder: SIA on D2, SIB on D3, SW (button) on D4. Library-free.
const int SIA = 2, SIB = 3, SW = 4;
int last;
long pos = 0;

void setup() {
  Serial.begin(9600);
  pinMode(SIA, INPUT); pinMode(SIB, INPUT); pinMode(SW, INPUT);
  last = digitalRead(SIA);
}

void loop() {
  int now = digitalRead(SIA);
  if (now != last && now == LOW) {
    pos += (digitalRead(SIB) == LOW) ? 1 : -1;
    Serial.print("position = ");
    Serial.println(pos);
  }
  last = now;
  if (digitalRead(SW) == LOW) Serial.println("button");
  delay(1);
}

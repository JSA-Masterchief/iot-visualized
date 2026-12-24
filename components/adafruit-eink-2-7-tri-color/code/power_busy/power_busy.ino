// Power the e-Paper breakout and read its BUSY pin, so you can see the panel is responding.
// Wiring: VIN -> 5V, GND -> GND, ENA -> D2, BUSY -> D3.
// ENA high keeps the regulator on. The guide says that pulling ENA low cuts power to the panel and the SRAM.
// The full refresh sequence needs the panel's own driver code (see the library the guide names), so this sketch only reads BUSY.

const int ENA_PIN = 2;
const int BUSY_PIN = 3;

void setup() {
  pinMode(ENA_PIN, OUTPUT);
  digitalWrite(ENA_PIN, HIGH);
  pinMode(BUSY_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.print("BUSY = ");
  Serial.println(digitalRead(BUSY_PIN) == HIGH ? "high (idle or busy, see the guide)" : "low");
  delay(1000);
}

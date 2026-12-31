// Detect a plug in the TRRS jack with the right switch pin. With no plug inserted, RSw is joined to the Right contact;
// with a plug in, RSw floats. Wiring: join the Right pad to GND with a wire, RSw -> D2 (internal pullup). Use a plug with nothing connected to it.

const int PIN_RSW = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_RSW, INPUT_PULLUP);
}

void loop() {
  Serial.println(digitalRead(PIN_RSW) == LOW ? "no plug" : "plug inserted");
  delay(500);
}

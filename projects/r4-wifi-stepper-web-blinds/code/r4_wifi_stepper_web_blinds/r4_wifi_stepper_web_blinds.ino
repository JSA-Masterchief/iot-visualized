// Web blind: a 28BYJ-48 through a ULN2003 raises and lowers a blind from a Wi-Fi page.
// Top switch (D2) and bottom switch (D3) stop the motor at each end. The sketch counts steps
// from the top. The LED (D12) is on while the blind moves. Half-step drive for smoother motion.
#include <WiFiS3.h>

const char WIFI_SSID[] = "YOUR_NETWORK";
const char WIFI_PASS[] = "YOUR_PASSWORD";
const byte COIL[4] = {8, 9, 10, 11};
const byte TOP_SW = 2;
const byte BOTTOM_SW = 3;
const byte MOVE_LED = 12;
const long BLIND_STEPS = 2400;       // half-steps from fully up to fully down
const int STEP_DELAY_MS = 2;

const byte PHASE[8][4] = {
  {1, 0, 0, 0}, {1, 1, 0, 0}, {0, 1, 0, 0}, {0, 1, 1, 0},
  {0, 0, 1, 0}, {0, 0, 1, 1}, {0, 0, 0, 1}, {1, 0, 0, 1},
};

WiFiServer server(80);
long position = 0;      // 0 = fully up
int phase = 0;
int direction = 0;      // +1 down, -1 up, 0 stopped

void applyPhase() {
  for (byte i = 0; i < 4; i++) digitalWrite(COIL[i], PHASE[phase][i]);
}

void stopMotor() {
  direction = 0;
  for (byte i = 0; i < 4; i++) digitalWrite(COIL[i], LOW);
  digitalWrite(MOVE_LED, LOW);
}

void moveOneStep() {
  if (direction > 0) {
    if (digitalRead(BOTTOM_SW) == LOW || position >= BLIND_STEPS) { stopMotor(); return; }
    phase = (phase + 1) % 8;
    position++;
  } else if (direction < 0) {
    if (digitalRead(TOP_SW) == LOW || position <= 0) { stopMotor(); return; }
    phase = (phase + 7) % 8;
    position--;
  } else {
    return;
  }
  applyPhase();
  delay(STEP_DELAY_MS);
}

void sendPage(WiFiClient &client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width'>");
  client.println("<title>Blind</title></head><body style='font-family:sans-serif;text-align:center'>");
  client.println("<h1>Blind</h1>");
  client.print("<p>Position: ");
  client.print(position * 100 / BLIND_STEPS);
  client.println(" % down</p>");
  client.println("<p><a href='/up'>Up</a> &nbsp; <a href='/stop'>Stop</a> &nbsp; <a href='/down'>Down</a></p>");
  client.println("</body></html>");
}

void setup() {
  pinMode(TOP_SW, INPUT_PULLUP);
  pinMode(BOTTOM_SW, INPUT_PULLUP);
  pinMode(MOVE_LED, OUTPUT);
  for (byte i = 0; i < 4; i++) pinMode(COIL[i], OUTPUT);
  Serial.begin(115200);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  Serial.print("Open http://");
  Serial.println(WiFi.localIP());
  server.begin();
}

void loop() {
  WiFiClient client = server.available();
  if (client) {
    String request = client.readStringUntil('\r');
    if (request.indexOf("GET /up") >= 0) { direction = -1; digitalWrite(MOVE_LED, HIGH); }
    else if (request.indexOf("GET /down") >= 0) { direction = 1; digitalWrite(MOVE_LED, HIGH); }
    else if (request.indexOf("GET /stop") >= 0) stopMotor();
    sendPage(client);
    delay(1);
    client.stop();
  }
  moveOneStep();
}

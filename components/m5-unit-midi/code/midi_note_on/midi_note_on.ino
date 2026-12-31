// Unit MIDI: sends a MIDI Note On and Note Off for middle C (note 60) once a second.
// MIDI is 31250 baud. SoftwareSerial sends it on D3; the Serial Monitor is not used.
// Wiring: Grove black to GND, red to 5V, yellow (UART_RX on the Unit) to D3, white (UART_TX) is not used here.
#include <SoftwareSerial.h>

SoftwareSerial midi(2, 3);   // RX (unused), TX on D3

void setup() {
  midi.begin(31250);
}

void loop() {
  midi.write((uint8_t)0x90);  // Note On, channel 1
  midi.write((uint8_t)60);    // middle C
  midi.write((uint8_t)100);   // velocity
  delay(1000);
  midi.write((uint8_t)0x80);  // Note Off, channel 1
  midi.write((uint8_t)60);
  midi.write((uint8_t)0);
  delay(1000);
}

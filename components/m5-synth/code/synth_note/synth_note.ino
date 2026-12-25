// Play a MIDI note
// Sends one MIDI note (middle C, 1 second) to Unit Synth.
// Uses SoftwareSerial for the transmit side only: the board's D3 pin goes to the unit's UART_RX (yellow) wire.
// The docs say the unit takes standard MIDI over serial but do not give a baud rate. MIDI is 31250 baud by standard.
// Power the unit from 5V and GND. Software serial at this speed can be unreliable on a busy board.
#include <SoftwareSerial.h>
SoftwareSerial midi(2, 3);  // RX (unused) on D2, TX on D3

void setup() {
  midi.begin(31250);
  delay(500);
}

void loop() {
  midi.write((byte)0x90);  // note on, channel 1
  midi.write((byte)60);    // middle C
  midi.write((byte)100);   // velocity
  delay(1000);
  midi.write((byte)0x80);  // note off, channel 1
  midi.write((byte)60);
  midi.write((byte)0);
  delay(1000);
}

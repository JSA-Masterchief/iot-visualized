// The H3LIS200DL is a 3.3 V part. Power it from the Uno's 3V3 pin only.
// Its I2C and SPI lines are 3.3 V logic, so they need a level shifter before they reach a 5 V Uno.
// This board runs no sketch on its own; add the level shifter and an I2C read to use the data.
void setup() {}
void loop() {}

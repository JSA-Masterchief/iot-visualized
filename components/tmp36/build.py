"""TMP36 analog temperature sensor, TO-92. Units: mm.
Lead spacing 1.27 mm (KiCad TO-92_Inline); pin order +Vs, Vout, GND from the Analog Devices datasheet."""
import kit
kit.start()
P = kit.palette()
kit.to92("body", 0.0, 0.0, P["ic"], P["tin"], "TMP36")
kit.part_anchor("die", 0, 0.8, 5.6)
for i, nm in enumerate(("VS", "VOUT", "GND")):
    kit.pin_anchor(nm, -1.27 + i * 1.27, 0, -13.5 - (2.5 if i == 1 else 0))
kit.export()

"""LM1117-5.0 fixed 5 V regulator, TO-220. Units: mm. Lead spacing from KiCad TO-220-3_Vertical; pin order from TI LM1117 Table 6-1."""
import kit, fam
kit.start()
fam.to220(["GND", "VOUT", "VIN"], "LM1117-5.0")
kit.export()

"""MCP1700 low-dropout regulator, TO-92. Units: mm. TO-92 lead spacing from KiCad TO-92_Inline."""
import kit, fam
kit.start()
fam.to92(['GND', 'VIN', 'VOUT'], '1700')
kit.export()

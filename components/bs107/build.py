"""onsemi BS107 N-channel MOSFET, TO-92 (BS107/D). Units: mm. TO-92 lead spacing from KiCad TO-92_Inline; pins left to right, flat face toward -Y."""
import kit, fam
kit.start()
fam.to92(['D', 'G', 'S'], 'BS107')
kit.export()

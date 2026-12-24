"""IRLB8721 HEXFET, TO-220AB. Pin order from the Infineon datasheet (Gate, Drain, Source). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins follow the datasheet."""
import kit, fam
kit.start()
fam.to220(['G', 'D', 'S'], 'IRLB8721')
kit.export()

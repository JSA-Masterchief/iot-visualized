"""onsemi FQP47P06 P-channel QFET MOSFET, TO-220-3LD (FQP47P06/D). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['G', 'D', 'S'], 'FQP47P06')
kit.export()

"""Batch essentials_5: four more Pololu NEMA 8/14 bipolar steppers and four more Pololu micro metal gearmotors (specs from each Pololu product page)."""
from batch_essentials_0 import *
from batch_essentials_3 import stepper, STEP_SKETCH, STEP_GOTCHA
from batch_essentials_4 import micro_metal

PO = "https://www.pololu.com/product/"


def stp(num, folder, model, nema, size, length, volts, amps, ohms, mh, torque, wt, shaft, hole, shaft_len, mmlabel):
    stepper(f"pololu-stepper-{mmlabel}-{num}", f"Pololu bipolar stepper 200 steps/rev {size:g}x{length:g} mm {volts} V {amps} A ({num})",
            f"A {nema} bipolar stepper: 200 steps per revolution, {amps} A per coil at {volts} V, {shaft} mm D-shaft.",
            f"Pololu {num} ({model}) {nema} stepper.", float(size), float(length), hole, shaft / 2, shaft_len,
            [["Size", f"{size:g} mm square × {length:g} mm, not including the shaft ({nema}) (page)"], ["Weight", wt + " (page)"], ["Shaft", f"{shaft} mm “D” (page)"], ["Steps per revolution", "200 (page)"],
             ["Current rating", f"{amps} per coil (page)".replace("0.", "0.") if False else f"{amps_txt[num]} per coil (page)"], ["Voltage rating", f"{volts} V (page)"], ["Resistance", f"{ohms} Ω per coil (page)"],
             ["Holding torque", torque + " (page)"], ["Inductance", f"{mh} mH per coil (page)"], ["Lead length", "30 cm (12″) (page)"]],
            STEP_GOTCHA + [f"The rated {volts} V is the voltage that gives the rated current through the winding resistance; real drivers use a higher supply and limit the current to about {amps_txt[num]} per coil.",
                           "The hole spacing and shaft length are not on the product page; the model uses estimates."],
            [S(f"Pololu product page {num}", PO + str(num), "size, steps, current, voltage, resistance, holding torque, wire pairs"),
             S(f"{model} datasheet (PDF)", f"https://www.pololu.com/file/{folder}/{model}.pdf", "manufacturer datasheet")],
            "Square size and length follow the product page; the shaft length, holes and leads are approximate.", "One turn each way", f"stepper_{num}", STEP_SKETCH, (55, 60, 55))


amps_txt = {1207: "280 mA", 1208: "500 mA", 1209: "1 A", 2256: "800 mA"}
stp(1207, "0J690", "SY35ST26-0284A", "NEMA 14", 35, 26, 7.4, 0.28, 26, 19.2, "650 g-cm (9 oz-in)", "130 g (4.5 oz)", 5, 13.0, 18.0, "nema14")
stp(1208, "0J688", "SY35ST28-0504A", "NEMA 14", 35, 28, 10, 0.5, 20, 13.5, "1 kg-cm (14 oz-in)", "140 g (5 oz)", 5, 13.0, 18.0, "nema14")
stp(1209, "0J689", "SY35ST36-1004A", "NEMA 14", 35, 36, 2.7, 1, 2.7, 4.3, "1.4 kg-cm (20 oz-in)", "180 g (6 oz)", 5, 13.0, 18.0, "nema14")
stp(2256, "0J1842", "SY20STH42-0804A", "NEMA 8", 20, 42, 4.3, 0.8, 5.4, 1.5, "300 g-cm (4.2 oz-in)", "80 g (2.8 oz)", 4, 7.75, 15.0, "nema8")

micro_metal("pololu-micro-metal-gearmotor-hp-6v-5", 1000, "5:1", "4.995", "HP 6V", 6, 6100, 120, "0.11 kg⋅cm (1.5 oz⋅in)", "1.6", False)
micro_metal("pololu-micro-metal-gearmotor-hp-6v-30", 1093, "30:1", "29.86", "HP 6V", 6, 1000, 100, "0.57 kg⋅cm (7.9 oz⋅in)", "1.6", False)
micro_metal("pololu-micro-metal-gearmotor-hp-6v-100", 1101, "100:1", "100.37", "HP 6V", 6, 310, 100, "1.7 kg⋅cm (23 oz⋅in)", "1.6", False)
micro_metal("pololu-micro-metal-gearmotor-lp-6v-298", 1094, "298:1", "297.92", "LP 6V", 6, 45, 40, "2.0 kg⋅cm (27 oz⋅in)", "0.36", False)

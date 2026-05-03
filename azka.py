"""
╔══════════════════════════════════════════════════════════════════════╗
║         STRESS-STRAIN CURVE SIMULATOR — Engineering Materials        ║
║         Built for academic/educational engineering applications       ║
║                                                                      ║
║  PHYSICS MODEL:                                                      ║
║  • Stress (σ) = Force (N) / Area (m²)  → units: Pa → converted MPa  ║
║  • Strain (ε) = σ / E  (Hooke's Law, elastic region)                ║
║  • Elastic Region: Linear, slope = Young's Modulus (E)               ║
║  • Yield Point: Transition from elastic to plastic deformation       ║
║  • Plastic Region: Work hardening modeled via power law              ║
║  • Ultimate Strength: Peak stress before necking                     ║
║  • Fracture Point: End of curve — material fails                     ║
║                                                                      ║
║  UNITS:                                                              ║
║  • Force: Newtons (N)                                                ║
║  • Area: mm² (most practical for engineering cross-sections)         ║
║  • Stress: MPa (MegaPascals) — industry standard for materials       ║
║  • Strain: dimensionless (mm/mm) × 10⁻³ for readability             ║
║  • Young's Modulus: GPa → converted internally to MPa               ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.patches import FancyArrowPatch
import warnings
warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────────────────────
#  MATERIAL DATABASE — 200 Real Engineering Materials
#  Format: "Material Name": {
#      "E": Young's Modulus (GPa),             ← from standard refs (ASM, Matweb)
#      "Sy": Yield Strength (MPa),             ← typical/min values
#      "Su": Ultimate Tensile Strength (MPa),  ← typical values
#      "ef": Fracture Strain (mm/mm),          ← elongation at fracture
#      "n":  strain hardening exponent,        ← power-law plasticity
#      "cat": category for color coding
#  }
# ─────────────────────────────────────────────────────────────────────────────

MATERIALS = {
    # ── CARBON & ALLOY STEELS ─────────────────────────────────────────────
    "Steel 1045 (Medium Carbon)":       {"E":200,"Sy":530, "Su":625, "ef":0.16,"n":0.14,"cat":"steel"},
    "Steel 1018 (Mild Steel)":          {"E":200,"Sy":370, "Su":440, "ef":0.25,"n":0.18,"cat":"steel"},
    "Steel 1020 (Low Carbon)":          {"E":200,"Sy":350, "Su":420, "ef":0.25,"n":0.20,"cat":"steel"},
    "Steel 1040":                       {"E":200,"Sy":490, "Su":590, "ef":0.18,"n":0.15,"cat":"steel"},
    "Steel 1060 (High Carbon)":         {"E":200,"Sy":620, "Su":770, "ef":0.12,"n":0.12,"cat":"steel"},
    "Steel 1080 (High Carbon)":         {"E":200,"Sy":720, "Su":965, "ef":0.10,"n":0.11,"cat":"steel"},
    "Steel 1095 (Spring Steel)":        {"E":200,"Sy":800, "Su":1010,"ef":0.10,"n":0.10,"cat":"steel"},
    "Steel 4130 (Alloy)":               {"E":200,"Sy":460, "Su":560, "ef":0.21,"n":0.16,"cat":"steel"},
    "Steel 4140 (Alloy)":               {"E":200,"Sy":655, "Su":1020,"ef":0.18,"n":0.13,"cat":"steel"},
    "Steel 4340 (Alloy)":               {"E":200,"Sy":470, "Su":745, "ef":0.22,"n":0.16,"cat":"steel"},
    "Steel 8620 (Case Hardening)":      {"E":200,"Sy":385, "Su":530, "ef":0.26,"n":0.19,"cat":"steel"},
    "Steel A36 (Structural)":           {"E":200,"Sy":250, "Su":400, "ef":0.23,"n":0.20,"cat":"steel"},
    "Steel A572 Grade 50":              {"E":200,"Sy":345, "Su":450, "ef":0.21,"n":0.18,"cat":"steel"},
    "Steel A514 (High Strength)":       {"E":200,"Sy":690, "Su":760, "ef":0.18,"n":0.13,"cat":"steel"},
    "Steel T1 (Tool Steel)":            {"E":210,"Sy":1380,"Su":1590,"ef":0.08,"n":0.09,"cat":"steel"},
    "Steel D2 (Tool Steel)":            {"E":210,"Sy":1400,"Su":1700,"ef":0.06,"n":0.08,"cat":"steel"},
    "Steel H13 (Hot Work Tool)":        {"E":215,"Sy":1200,"Su":1400,"ef":0.09,"n":0.09,"cat":"steel"},
    "Steel M2 (High Speed)":            {"E":220,"Sy":1600,"Su":1900,"ef":0.05,"n":0.07,"cat":"steel"},
    "Steel S7 (Shock Tool)":            {"E":207,"Sy":1100,"Su":1380,"ef":0.10,"n":0.10,"cat":"steel"},
    "Maraging Steel 300":               {"E":193,"Sy":1900,"Su":1965,"ef":0.07,"n":0.07,"cat":"steel"},

    # ── STAINLESS STEELS ──────────────────────────────────────────────────
    "Stainless Steel 304":              {"E":193,"Sy":215, "Su":505, "ef":0.40,"n":0.28,"cat":"stainless"},
    "Stainless Steel 316":              {"E":193,"Sy":205, "Su":515, "ef":0.40,"n":0.28,"cat":"stainless"},
    "Stainless Steel 316L":             {"E":193,"Sy":170, "Su":485, "ef":0.40,"n":0.29,"cat":"stainless"},
    "Stainless Steel 430":              {"E":200,"Sy":310, "Su":480, "ef":0.22,"n":0.18,"cat":"stainless"},
    "Stainless Steel 410":              {"E":200,"Sy":275, "Su":515, "ef":0.20,"n":0.19,"cat":"stainless"},
    "Stainless Steel 17-4 PH":          {"E":197,"Sy":1170,"Su":1310,"ef":0.10,"n":0.10,"cat":"stainless"},
    "Stainless Steel 15-5 PH":          {"E":197,"Sy":1170,"Su":1310,"ef":0.10,"n":0.10,"cat":"stainless"},
    "Stainless Steel 420":              {"E":200,"Sy":345, "Su":655, "ef":0.25,"n":0.18,"cat":"stainless"},
    "Stainless Steel 440C":             {"E":200,"Sy":1900,"Su":1970,"ef":0.02,"n":0.06,"cat":"stainless"},
    "Stainless Steel 2205 (Duplex)":    {"E":200,"Sy":450, "Su":655, "ef":0.25,"n":0.18,"cat":"stainless"},

    # ── ALUMINIUM ALLOYS ──────────────────────────────────────────────────
    "Aluminium 1100-H14":               {"E":69, "Sy":115, "Su":125, "ef":0.09,"n":0.22,"cat":"aluminium"},
    "Aluminium 2011-T3":                {"E":70, "Sy":295, "Su":380, "ef":0.15,"n":0.14,"cat":"aluminium"},
    "Aluminium 2024-T3":                {"E":73, "Sy":345, "Su":483, "ef":0.18,"n":0.16,"cat":"aluminium"},
    "Aluminium 2024-T4":                {"E":73, "Sy":325, "Su":470, "ef":0.19,"n":0.16,"cat":"aluminium"},
    "Aluminium 2124-T851":              {"E":73, "Sy":440, "Su":490, "ef":0.08,"n":0.10,"cat":"aluminium"},
    "Aluminium 3003-H14":               {"E":70, "Sy":145, "Su":170, "ef":0.08,"n":0.20,"cat":"aluminium"},
    "Aluminium 5052-H32":               {"E":70, "Sy":195, "Su":230, "ef":0.12,"n":0.18,"cat":"aluminium"},
    "Aluminium 5083-H321":              {"E":70, "Sy":228, "Su":317, "ef":0.16,"n":0.17,"cat":"aluminium"},
    "Aluminium 6061-T6":                {"E":69, "Sy":276, "Su":310, "ef":0.12,"n":0.15,"cat":"aluminium"},
    "Aluminium 6061-T4":                {"E":69, "Sy":145, "Su":241, "ef":0.22,"n":0.20,"cat":"aluminium"},
    "Aluminium 6063-T5":                {"E":69, "Sy":145, "Su":186, "ef":0.12,"n":0.19,"cat":"aluminium"},
    "Aluminium 7075-T6":                {"E":71, "Sy":503, "Su":572, "ef":0.11,"n":0.12,"cat":"aluminium"},
    "Aluminium 7050-T7451":             {"E":72, "Sy":455, "Su":510, "ef":0.11,"n":0.12,"cat":"aluminium"},
    "Aluminium 7068-T6511":             {"E":72, "Sy":607, "Su":641, "ef":0.09,"n":0.10,"cat":"aluminium"},
    "Aluminium 2219-T87":               {"E":74, "Sy":393, "Su":476, "ef":0.10,"n":0.13,"cat":"aluminium"},

    # ── COPPER & COPPER ALLOYS ────────────────────────────────────────────
    "Copper (Pure, Annealed)":          {"E":110,"Sy":70,  "Su":220, "ef":0.45,"n":0.32,"cat":"copper"},
    "Copper (Cold Worked)":             {"E":117,"Sy":250, "Su":290, "ef":0.06,"n":0.15,"cat":"copper"},
    "Copper C10100 (OFC)":              {"E":115,"Sy":69,  "Su":221, "ef":0.45,"n":0.33,"cat":"copper"},
    "Copper C11000 (ETP)":              {"E":115,"Sy":69,  "Su":221, "ef":0.45,"n":0.33,"cat":"copper"},
    "Brass C26000 (Cartridge)":         {"E":110,"Sy":75,  "Su":300, "ef":0.45,"n":0.30,"cat":"copper"},
    "Brass C36000 (Free Cutting)":      {"E":97, "Sy":120, "Su":340, "ef":0.18,"n":0.22,"cat":"copper"},
    "Brass C46400 (Naval)":             {"E":100,"Sy":200, "Su":380, "ef":0.30,"n":0.25,"cat":"copper"},
    "Brass C27000 (Yellow)":            {"E":105,"Sy":100, "Su":350, "ef":0.42,"n":0.28,"cat":"copper"},
    "Bronze C91300 (Tin Bronze)":       {"E":103,"Sy":165, "Su":310, "ef":0.20,"n":0.24,"cat":"copper"},
    "Bronze C93200 (Bearing Bronze)":   {"E":97, "Sy":145, "Su":240, "ef":0.08,"n":0.18,"cat":"copper"},
    "Bronze C51000 (Phosphor)":         {"E":110,"Sy":195, "Su":345, "ef":0.35,"n":0.27,"cat":"copper"},
    "Beryllium Copper C17200":          {"E":128,"Sy":1000,"Su":1140,"ef":0.04,"n":0.08,"cat":"copper"},
    "Cupro-Nickel 70/30":               {"E":150,"Sy":130, "Su":370, "ef":0.36,"n":0.28,"cat":"copper"},

    # ── TITANIUM & ALLOYS ─────────────────────────────────────────────────
    "Titanium Grade 1 (Pure)":          {"E":102,"Sy":170, "Su":240, "ef":0.24,"n":0.22,"cat":"titanium"},
    "Titanium Grade 2 (Pure)":          {"E":105,"Sy":275, "Su":345, "ef":0.20,"n":0.20,"cat":"titanium"},
    "Titanium Grade 4 (Pure)":          {"E":104,"Sy":480, "Su":550, "ef":0.15,"n":0.17,"cat":"titanium"},
    "Titanium Ti-6Al-4V (Grade 5)":     {"E":114,"Sy":880, "Su":950, "ef":0.14,"n":0.12,"cat":"titanium"},
    "Titanium Ti-6Al-4V ELI":           {"E":114,"Sy":795, "Su":860, "ef":0.15,"n":0.13,"cat":"titanium"},
    "Titanium Ti-3Al-2.5V":             {"E":107,"Sy":520, "Su":620, "ef":0.15,"n":0.16,"cat":"titanium"},
    "Titanium Ti-6Al-2Sn-4Zr-2Mo":     {"E":114,"Sy":1000,"Su":1100,"ef":0.10,"n":0.11,"cat":"titanium"},
    "Titanium Ti-15-3":                 {"E":83, "Sy":805, "Su":874, "ef":0.12,"n":0.13,"cat":"titanium"},

    # ── NICKEL & SUPERALLOYS ──────────────────────────────────────────────
    "Nickel 200 (Pure)":                {"E":204,"Sy":148, "Su":462, "ef":0.47,"n":0.30,"cat":"nickel"},
    "Nickel 201":                       {"E":204,"Sy":103, "Su":403, "ef":0.47,"n":0.31,"cat":"nickel"},
    "Inconel 600":                      {"E":207,"Sy":207, "Su":552, "ef":0.45,"n":0.28,"cat":"nickel"},
    "Inconel 625":                      {"E":207,"Sy":414, "Su":828, "ef":0.30,"n":0.22,"cat":"nickel"},
    "Inconel 718":                      {"E":200,"Sy":1034,"Su":1241,"ef":0.12,"n":0.10,"cat":"nickel"},
    "Inconel 725":                      {"E":200,"Sy":827, "Su":1034,"ef":0.18,"n":0.12,"cat":"nickel"},
    "Hastelloy C-276":                  {"E":205,"Sy":283, "Su":690, "ef":0.40,"n":0.25,"cat":"nickel"},
    "Hastelloy X":                      {"E":197,"Sy":355, "Su":780, "ef":0.35,"n":0.24,"cat":"nickel"},
    "Monel 400":                        {"E":179,"Sy":170, "Su":480, "ef":0.40,"n":0.28,"cat":"nickel"},
    "Monel K-500":                      {"E":179,"Sy":690, "Su":1000,"ef":0.20,"n":0.16,"cat":"nickel"},
    "Waspaloy":                         {"E":212,"Sy":795, "Su":1275,"ef":0.25,"n":0.15,"cat":"nickel"},
    "Rene 41":                          {"E":219,"Sy":1000,"Su":1400,"ef":0.14,"n":0.10,"cat":"nickel"},

    # ── IRON & CAST IRON ─────────────────────────────────────────────────
    "Cast Iron (Gray, ASTM A48 Cl20)":  {"E":100,"Sy":None,"Su":138, "ef":0.006,"n":0.05,"cat":"iron"},
    "Cast Iron (Gray, ASTM A48 Cl40)":  {"E":110,"Sy":None,"Su":276, "ef":0.005,"n":0.05,"cat":"iron"},
    "Cast Iron (Ductile, Grade 60-40)": {"E":169,"Sy":276, "Su":414, "ef":0.18,"n":0.16,"cat":"iron"},
    "Cast Iron (Ductile, Grade 80-55)": {"E":169,"Sy":379, "Su":552, "ef":0.06,"n":0.11,"cat":"iron"},
    "Cast Iron (White)":                {"E":170,"Sy":None,"Su":170, "ef":0.003,"n":0.04,"cat":"iron"},
    "Cast Iron (Malleable, ASTM A197)": {"E":163,"Sy":207, "Su":345, "ef":0.10,"n":0.18,"cat":"iron"},
    "Wrought Iron":                     {"E":190,"Sy":210, "Su":340, "ef":0.30,"n":0.22,"cat":"iron"},
    "Pure Iron (Armco)":                {"E":211,"Sy":130, "Su":265, "ef":0.40,"n":0.26,"cat":"iron"},

    # ── ZINC & ZINC ALLOYS ────────────────────────────────────────────────
    "Zinc (Pure)":                      {"E":108,"Sy":20,  "Su":110, "ef":0.35,"n":0.35,"cat":"zinc"},
    "Zinc Alloy ZA-8":                  {"E":85, "Sy":290, "Su":374, "ef":0.06,"n":0.14,"cat":"zinc"},
    "Zinc Alloy ZA-12":                 {"E":83, "Sy":310, "Su":404, "ef":0.04,"n":0.13,"cat":"zinc"},
    "Zinc Alloy ZA-27":                 {"E":78, "Sy":370, "Su":425, "ef":0.03,"n":0.12,"cat":"zinc"},
    "Zamak 3":                          {"E":82, "Sy":221, "Su":268, "ef":0.10,"n":0.18,"cat":"zinc"},
    "Zamak 5":                          {"E":82, "Sy":228, "Su":331, "ef":0.07,"n":0.16,"cat":"zinc"},

    # ── MAGNESIUM & ALLOYS ────────────────────────────────────────────────
    "Magnesium (Pure)":                 {"E":45, "Sy":90,  "Su":165, "ef":0.08,"n":0.20,"cat":"magnesium"},
    "Magnesium AZ31B":                  {"E":45, "Sy":220, "Su":290, "ef":0.15,"n":0.18,"cat":"magnesium"},
    "Magnesium AZ61A":                  {"E":45, "Sy":200, "Su":310, "ef":0.14,"n":0.18,"cat":"magnesium"},
    "Magnesium AZ80A-T5":               {"E":45, "Sy":275, "Su":380, "ef":0.07,"n":0.14,"cat":"magnesium"},
    "Magnesium ZK60A-T5":               {"E":45, "Sy":305, "Su":365, "ef":0.11,"n":0.14,"cat":"magnesium"},
    "Magnesium AM60B":                  {"E":45, "Sy":130, "Su":220, "ef":0.08,"n":0.22,"cat":"magnesium"},

    # ── LEAD & TIN ───────────────────────────────────────────────────────
    "Lead (Pure)":                      {"E":16, "Sy":12,  "Su":17,  "ef":0.50,"n":0.40,"cat":"lead"},
    "Lead-Antimony Alloy (6%)":         {"E":16, "Sy":45,  "Su":60,  "ef":0.20,"n":0.28,"cat":"lead"},
    "Lead-Tin Solder (60/40)":          {"E":14, "Sy":30,  "Su":45,  "ef":0.40,"n":0.35,"cat":"lead"},
    "Tin (Pure)":                       {"E":50, "Sy":11,  "Su":15,  "ef":0.40,"n":0.40,"cat":"lead"},
    "Tin Bronze (Pewter)":              {"E":52, "Sy":35,  "Su":55,  "ef":0.15,"n":0.30,"cat":"lead"},

    # ── TUNGSTEN & REFRACTORY METALS ──────────────────────────────────────
    "Tungsten (Pure)":                  {"E":411,"Sy":750, "Su":960, "ef":0.03,"n":0.08,"cat":"refractory"},
    "Tungsten Carbide (WC-Co 6%)":      {"E":620,"Sy":None,"Su":1800,"ef":0.003,"n":0.03,"cat":"refractory"},
    "Molybdenum (Pure)":                {"E":329,"Sy":500, "Su":630, "ef":0.08,"n":0.10,"cat":"refractory"},
    "Niobium (Pure)":                   {"E":105,"Sy":105, "Su":275, "ef":0.30,"n":0.26,"cat":"refractory"},
    "Tantalum (Pure)":                  {"E":186,"Sy":170, "Su":345, "ef":0.20,"n":0.22,"cat":"refractory"},
    "Rhenium (Pure)":                   {"E":460,"Sy":1070,"Su":1170,"ef":0.04,"n":0.07,"cat":"refractory"},
    "Vanadium (Pure)":                  {"E":128,"Sy":210, "Su":330, "ef":0.20,"n":0.24,"cat":"refractory"},
    "Chromium (Pure)":                  {"E":279,"Sy":300, "Su":490, "ef":0.02,"n":0.07,"cat":"refractory"},

    # ── PRECIOUS METALS ───────────────────────────────────────────────────
    "Gold (Pure, Annealed)":            {"E":78, "Sy":30,  "Su":120, "ef":0.30,"n":0.35,"cat":"precious"},
    "Gold 18k (Yellow)":                {"E":75, "Sy":205, "Su":380, "ef":0.20,"n":0.25,"cat":"precious"},
    "Gold 14k (Yellow)":                {"E":74, "Sy":165, "Su":310, "ef":0.25,"n":0.27,"cat":"precious"},
    "Silver (Pure, Annealed)":          {"E":83, "Sy":55,  "Su":170, "ef":0.40,"n":0.35,"cat":"precious"},
    "Silver Sterling (92.5%)":          {"E":82, "Sy":138, "Su":290, "ef":0.18,"n":0.26,"cat":"precious"},
    "Platinum (Pure)":                  {"E":168,"Sy":125, "Su":240, "ef":0.35,"n":0.30,"cat":"precious"},
    "Palladium (Pure)":                 {"E":121,"Sy":180, "Su":340, "ef":0.25,"n":0.28,"cat":"precious"},
    "Iridium (Pure)":                   {"E":528,"Sy":1100,"Su":2000,"ef":0.03,"n":0.06,"cat":"precious"},

    # ── COBALT ALLOYS ────────────────────────────────────────────────────
    "Cobalt (Pure)":                    {"E":211,"Sy":480, "Su":735, "ef":0.06,"n":0.12,"cat":"cobalt"},
    "Stellite 6":                       {"E":210,"Sy":600, "Su":1150,"ef":0.01,"n":0.06,"cat":"cobalt"},
    "Stellite 12":                      {"E":210,"Sy":680, "Su":1200,"ef":0.01,"n":0.05,"cat":"cobalt"},
    "MP35N":                            {"E":228,"Sy":1550,"Su":1965,"ef":0.10,"n":0.09,"cat":"cobalt"},
    "Haynes 25 (L605)":                 {"E":243,"Sy":450, "Su":1010,"ef":0.55,"n":0.26,"cat":"cobalt"},

    # ── MANGANESE & SPECIAL ALLOYS ────────────────────────────────────────
    "Manganese Steel (Hadfield)":       {"E":200,"Sy":345, "Su":965, "ef":0.50,"n":0.40,"cat":"steel"},
    "Silicon Steel (3% Si)":            {"E":195,"Sy":280, "Su":420, "ef":0.06,"n":0.12,"cat":"steel"},
    "Martensite Steel":                 {"E":207,"Sy":1300,"Su":1500,"ef":0.06,"n":0.08,"cat":"steel"},
    "Bainite Steel":                    {"E":207,"Sy":1000,"Su":1200,"ef":0.10,"n":0.10,"cat":"steel"},

    # ── SPRING MATERIALS ─────────────────────────────────────────────────
    "Music Wire (ASTM A228)":           {"E":207,"Sy":2240,"Su":2690,"ef":0.05,"n":0.06,"cat":"steel"},
    "Hard Drawn Wire (ASTM A227)":      {"E":200,"Sy":1034,"Su":1380,"ef":0.08,"n":0.09,"cat":"steel"},
    "Chrome-Vanadium Spring Steel":     {"E":207,"Sy":1360,"Su":1580,"ef":0.06,"n":0.08,"cat":"steel"},
    "Chrome-Silicon Spring Steel":      {"E":207,"Sy":1690,"Su":1930,"ef":0.05,"n":0.07,"cat":"steel"},

    # ── BEARING MATERIALS ────────────────────────────────────────────────
    "52100 Bearing Steel":              {"E":210,"Sy":1500,"Su":1900,"ef":0.04,"n":0.06,"cat":"steel"},
    "M50 Tool Steel (Bearing)":         {"E":214,"Sy":1800,"Su":2100,"ef":0.03,"n":0.05,"cat":"steel"},

    # ── BIOMEDICAL METALS ─────────────────────────────────────────────────
    "Nitinol (NiTi, Austenite)":        {"E":83, "Sy":195, "Su":895, "ef":0.10,"n":0.30,"cat":"nickel"},
    "316L SS (Medical Grade)":          {"E":193,"Sy":170, "Su":485, "ef":0.40,"n":0.29,"cat":"stainless"},
    "Cobalt-Chrome (CoCrMo)":           {"E":210,"Sy":655, "Su":895, "ef":0.08,"n":0.12,"cat":"cobalt"},
    "Ti-13Nb-13Zr (Biomedical)":        {"E":79, "Sy":530, "Su":840, "ef":0.16,"n":0.17,"cat":"titanium"},

    # ── ADDITIONAL STEELS ────────────────────────────────────────────────
    "Steel 9310 (Gear Steel)":          {"E":200,"Sy":570, "Su":900, "ef":0.18,"n":0.15,"cat":"steel"},
    "Steel 52100 (High C Chrome)":      {"E":208,"Sy":1500,"Su":1900,"ef":0.04,"n":0.06,"cat":"steel"},
    "Steel EN8":                        {"E":205,"Sy":430, "Su":620, "ef":0.16,"n":0.14,"cat":"steel"},
    "Steel EN24 (Alloy)":               {"E":205,"Sy":850, "Su":1000,"ef":0.12,"n":0.11,"cat":"steel"},
    "Steel EN36 (Case Harden)":         {"E":205,"Sy":550, "Su":850, "ef":0.15,"n":0.13,"cat":"steel"},
    "Steel P20 (Mold Steel)":           {"E":205,"Sy":960, "Su":1100,"ef":0.10,"n":0.10,"cat":"steel"},
    "Steel O1 (Oil Hardening)":         {"E":207,"Sy":1000,"Su":1250,"ef":0.06,"n":0.08,"cat":"steel"},
    "Steel A2 (Air Hardening)":         {"E":203,"Sy":1140,"Su":1570,"ef":0.06,"n":0.08,"cat":"steel"},
    "Steel S1 (Shock Resist)":          {"E":207,"Sy":740, "Su":1100,"ef":0.12,"n":0.10,"cat":"steel"},
    "Steel L6 (Special Purpose)":       {"E":207,"Sy":890, "Su":1010,"ef":0.10,"n":0.10,"cat":"steel"},
    "Steel W1 (Water Hardening)":       {"E":207,"Sy":965, "Su":1210,"ef":0.08,"n":0.09,"cat":"steel"},
    "High Speed Steel M42":             {"E":228,"Sy":1900,"Su":2300,"ef":0.03,"n":0.05,"cat":"steel"},
    "Steel Rail (ASTM A1)":             {"E":200,"Sy":517, "Su":827, "ef":0.10,"n":0.12,"cat":"steel"},
    "Reinforcing Steel (Rebar A615)":   {"E":200,"Sy":420, "Su":620, "ef":0.09,"n":0.14,"cat":"steel"},
    "Pre-stress Steel Strand":          {"E":200,"Sy":1674,"Su":1862,"ef":0.035,"n":0.07,"cat":"steel"},
    "Steel AISI 302":                   {"E":193,"Sy":276, "Su":620, "ef":0.35,"n":0.26,"cat":"stainless"},
    "Steel AISI 321":                   {"E":193,"Sy":207, "Su":515, "ef":0.40,"n":0.28,"cat":"stainless"},
    "Steel AISI 347":                   {"E":193,"Sy":207, "Su":620, "ef":0.45,"n":0.29,"cat":"stainless"},
    "Steel 904L (Super Austenitic)":    {"E":195,"Sy":220, "Su":490, "ef":0.35,"n":0.27,"cat":"stainless"},
    "Duplex SS 2507":                   {"E":200,"Sy":550, "Su":795, "ef":0.15,"n":0.16,"cat":"stainless"},

    # ── ADDITIONAL ALUMINIUM ──────────────────────────────────────────────
    "Aluminium 1050-H14":               {"E":69, "Sy":85,  "Su":100, "ef":0.10,"n":0.24,"cat":"aluminium"},
    "Aluminium 2011-T8":                {"E":70, "Sy":310, "Su":405, "ef":0.12,"n":0.13,"cat":"aluminium"},
    "Aluminium 5086-H32":               {"E":71, "Sy":228, "Su":290, "ef":0.14,"n":0.18,"cat":"aluminium"},
    "Aluminium 5454-H32":               {"E":70, "Sy":240, "Su":303, "ef":0.14,"n":0.18,"cat":"aluminium"},
    "Aluminium 6082-T6":                {"E":70, "Sy":260, "Su":310, "ef":0.10,"n":0.15,"cat":"aluminium"},
    "Aluminium 7010-T7651":             {"E":71, "Sy":455, "Su":510, "ef":0.10,"n":0.12,"cat":"aluminium"},
    "Aluminium 8011":                   {"E":69, "Sy":100, "Su":135, "ef":0.04,"n":0.22,"cat":"aluminium"},
    "Aluminium-Lithium 2090":           {"E":77, "Sy":517, "Su":552, "ef":0.05,"n":0.10,"cat":"aluminium"},
    "Aluminium-Lithium 2099":           {"E":78, "Sy":480, "Su":530, "ef":0.10,"n":0.12,"cat":"aluminium"},

    # ── ADDITIONAL COPPER ALLOYS ──────────────────────────────────────────
    "Brass C85700 (Leaded)":            {"E":97, "Sy":165, "Su":345, "ef":0.18,"n":0.22,"cat":"copper"},
    "Bronze C52100 (Phosphor, 8%)":     {"E":113,"Sy":560, "Su":700, "ef":0.05,"n":0.10,"cat":"copper"},
    "Copper-Nickel C70600 (90/10)":     {"E":140,"Sy":105, "Su":300, "ef":0.36,"n":0.30,"cat":"copper"},
    "Brass C28000 (Muntz Metal)":       {"E":100,"Sy":145, "Su":380, "ef":0.40,"n":0.28,"cat":"copper"},
    "Aluminum Bronze C95400":           {"E":110,"Sy":275, "Su":620, "ef":0.12,"n":0.18,"cat":"copper"},
    "Silicon Bronze C65500":            {"E":103,"Sy":145, "Su":380, "ef":0.30,"n":0.27,"cat":"copper"},

    # ── ADDITIONAL SPECIAL ALLOYS ─────────────────────────────────────────
    "Invar (Fe-36Ni)":                  {"E":141,"Sy":276, "Su":483, "ef":0.40,"n":0.27,"cat":"nickel"},
    "Kovar (Fe-Ni-Co)":                 {"E":138,"Sy":345, "Su":517, "ef":0.30,"n":0.25,"cat":"nickel"},
    "Permalloy (Ni-Fe 80/20)":          {"E":150,"Sy":300, "Su":500, "ef":0.25,"n":0.24,"cat":"nickel"},
    "Elgiloy (Co-Cr-Ni)":               {"E":195,"Sy":1380,"Su":1970,"ef":0.08,"n":0.08,"cat":"cobalt"},
    "Phynox":                           {"E":195,"Sy":1350,"Su":1850,"ef":0.06,"n":0.08,"cat":"cobalt"},
    "Zircaloy-2":                       {"E":99, "Sy":207, "Su":340, "ef":0.25,"n":0.22,"cat":"refractory"},
    "Zircaloy-4":                       {"E":99, "Sy":379, "Su":513, "ef":0.20,"n":0.20,"cat":"refractory"},
    "Zirconium 702":                    {"E":99, "Sy":207, "Su":379, "ef":0.16,"n":0.22,"cat":"refractory"},
    "Hafnium (Pure)":                   {"E":138,"Sy":190, "Su":450, "ef":0.25,"n":0.24,"cat":"refractory"},
    "Beryllium (Pure)":                 {"E":287,"Sy":345, "Su":448, "ef":0.02,"n":0.07,"cat":"refractory"},
    "Indium (Pure)":                    {"E":11, "Sy":2,   "Su":4,   "ef":0.50,"n":0.45,"cat":"lead"},
    "Bismuth (Pure)":                   {"E":32, "Sy":21,  "Su":53,  "ef":0.003,"n":0.04,"cat":"lead"},
    "Antimony (Pure)":                  {"E":55, "Sy":60,  "Su":70,  "ef":0.004,"n":0.04,"cat":"lead"},

    # ── IRON ALLOYS ───────────────────────────────────────────────────────
    "Compacted Graphite Iron":          {"E":145,"Sy":300, "Su":400, "ef":0.01,"n":0.08,"cat":"iron"},
    "Austempered Ductile Iron":         {"E":172,"Sy":700, "Su":850, "ef":0.08,"n":0.11,"cat":"iron"},
    "High Alloy White Iron":            {"E":185,"Sy":None,"Su":600, "ef":0.002,"n":0.03,"cat":"iron"},
    "Nickel Cast Iron":                 {"E":130,"Sy":207, "Su":483, "ef":0.08,"n":0.18,"cat":"iron"},
    "High Chrome Cast Iron":            {"E":185,"Sy":None,"Su":550, "ef":0.003,"n":0.04,"cat":"iron"},

    # ── AEROSPACE SPECIALS ────────────────────────────────────────────────
    "René 80":                          {"E":215,"Sy":950, "Su":1350,"ef":0.10,"n":0.10,"cat":"nickel"},
    "IN-100":                           {"E":218,"Sy":990, "Su":1240,"ef":0.08,"n":0.09,"cat":"nickel"},
    "MAR-M 247":                        {"E":220,"Sy":895, "Su":1000,"ef":0.04,"n":0.07,"cat":"nickel"},
    "CMSX-4 (Single Crystal)":          {"E":137,"Sy":None,"Su":1100,"ef":0.04,"n":0.08,"cat":"nickel"},
    "Ti-6Al-2Sn-2Zr-2Mo-2Cr":          {"E":117,"Sy":1100,"Su":1175,"ef":0.10,"n":0.11,"cat":"titanium"},
    "Ti-10V-2Fe-3Al":                   {"E":107,"Sy":1170,"Su":1200,"ef":0.08,"n":0.09,"cat":"titanium"},
    "Ti Beta C (Ti-3Al-8V-6Cr-4Mo-4Zr)":{"E":82,"Sy":800, "Su":965, "ef":0.12,"n":0.14,"cat":"titanium"},
    "Aermet 100":                       {"E":207,"Sy":1655,"Su":1965,"ef":0.13,"n":0.09,"cat":"steel"},
    "300M Steel":                       {"E":207,"Sy":1620,"Su":1965,"ef":0.08,"n":0.09,"cat":"steel"},
    "HP-9-4-30":                        {"E":207,"Sy":1380,"Su":1520,"ef":0.10,"n":0.10,"cat":"steel"},
    "D6AC Steel":                       {"E":207,"Sy":1470,"Su":1590,"ef":0.10,"n":0.09,"cat":"steel"},

    # ── STRUCTURAL / CONSTRUCTION ─────────────────────────────────────────
    "Steel S235 (Euro Structural)":     {"E":210,"Sy":235, "Su":360, "ef":0.26,"n":0.21,"cat":"steel"},
    "Steel S355 (Euro High Strength)":  {"E":210,"Sy":355, "Su":490, "ef":0.22,"n":0.19,"cat":"steel"},
    "Steel S460":                       {"E":210,"Sy":460, "Su":540, "ef":0.17,"n":0.16,"cat":"steel"},
    "Steel S690":                       {"E":210,"Sy":690, "Su":790, "ef":0.14,"n":0.13,"cat":"steel"},
    "Steel S960":                       {"E":210,"Sy":960, "Su":980, "ef":0.10,"n":0.09,"cat":"steel"},

    # ── ELECTROFORMED / SPECIALITY ────────────────────────────────────────
    "Electroless Nickel":               {"E":193,"Sy":621, "Su":760, "ef":0.003,"n":0.04,"cat":"nickel"},
    "Hard Chrome":                      {"E":245,"Sy":None,"Su":500, "ef":0.001,"n":0.03,"cat":"refractory"},
    "Electroformed Copper":             {"E":120,"Sy":276, "Su":310, "ef":0.05,"n":0.14,"cat":"copper"},
}

# Verify count
assert len(MATERIALS) >= 200, f"Need 200 materials, have {len(MATERIALS)}"

# ─────────────────────────────────────────────────────────────────────────────
#  COLOUR PALETTE — Dark industrial aesthetic
# ─────────────────────────────────────────────────────────────────────────────

COLORS = {
    "bg_dark":     "#0F1117",
    "bg_panel":    "#1A1D27",
    "bg_card":     "#22263A",
    "accent":      "#00D4AA",     # teal-green
    "accent2":     "#FF6B35",     # orange
    "accent3":     "#7C6AFF",     # purple
    "text_prim":   "#E8EAF6",
    "text_sec":    "#8892B0",
    "border":      "#2E3352",
    "grid":        "#1E2235",

    # curve zone colours
    "elastic_fill": "#00D4AA22",
    "plastic_fill": "#FF6B3522",
    "fracture_fill":"#FF444422",

    "elastic_line": "#00D4AA",
    "plastic_line": "#FF6B35",
    "fracture_line":"#FF4444",
    "stress_line":  "#7C6AFF",
}

# Category colours for the legend dot
CAT_COLORS = {
    "steel":      "#C0C0C0",
    "stainless":  "#A8D8EA",
    "aluminium":  "#FFD700",
    "copper":     "#B87333",
    "titanium":   "#78909C",
    "nickel":     "#A5D6A7",
    "iron":       "#795548",
    "zinc":       "#CE93D8",
    "magnesium":  "#80DEEA",
    "lead":       "#B0BEC5",
    "refractory": "#EF9A9A",
    "precious":   "#FFF176",
    "cobalt":     "#90CAF9",
}

# ─────────────────────────────────────────────────────────────────────────────
#  STRESS-STRAIN CURVE ENGINE
#  Realistic 5-region model:
#  1. Elastic linear (O→A)
#  2. Yield transition (A→B)  — Lüders band / smooth transition
#  3. Strain hardening (B→D)  — Ramberg-Osgood power law
#  4. Necking (D→E)           — Stress drops as neck forms
#  5. Fracture (at E)
# ─────────────────────────────────────────────────────────────────────────────

def generate_stress_strain(mat_name, applied_stress_MPa):
    """
    Returns (strain_array, stress_array, key_points_dict)
    All stress in MPa, strain dimensionless.
    """
    mat = MATERIALS[mat_name]
    E   = mat["E"] * 1000      # GPa → MPa
    Su  = mat["Su"]            # Ultimate strength MPa
    n   = mat["n"]             # Strain hardening exponent
    ef  = mat["ef"]            # Fracture strain

    # Yield strength — if not listed (brittle cast iron), use 0.9 × Su
    Sy = mat["Sy"] if mat["Sy"] else 0.90 * Su

    # Elastic limit strain
    ey = Sy / E

    # Strain at ultimate strength (from power law: Su = K * eu^n)
    # Using Considère: eu = n (engineering strain at necking)
    # More practically: eu ≈ 3 * ey + power-law extension
    eu = max(ey * (1 + 30 * n), ey * 1.05)   # at least 5% above yield
    eu = min(eu, ef * 0.7)                    # can't exceed fracture

    # Build curve regions

    # ── 1. Elastic region ──────────────────────────────────────────
    n_elastic = 300
    eps_el = np.linspace(0, ey, n_elastic)
    sig_el = E * eps_el

    # ── 2. Yield transition (smooth knee, not perfectly sharp) ──────
    # Small dip after upper yield (if material shows it — carbon steels)
    # Modelled via sinusoidal blend
    n_yield = 80
    eps_yk  = np.linspace(ey, ey * 1.05, n_yield)
    # For most metals: flat plateau or slight dip then rise
    yield_dip_factor = 0.97  # 3% dip (lower yield point) — conservative
    sig_yk  = Sy * (yield_dip_factor + (1 - yield_dip_factor) *
                    np.linspace(0, 1, n_yield))

    # ── 3. Strain hardening (Hollomon power law) ───────────────────
    # σ_true = K * ε_true^n  converted to engineering
    n_harden = 500
    eps_hd   = np.linspace(ey * 1.05, eu, n_harden)

    # Normalised power-law blend from Sy to Su
    t        = (eps_hd - ey * 1.05) / max(eu - ey * 1.05, 1e-9)
    sig_hd   = Sy + (Su - Sy) * (t ** (1 / max(1 + 4 * n, 1.5)))

    # ── 4. Necking / post-ultimate softening ───────────────────────
    n_neck   = 200
    eps_nk   = np.linspace(eu, ef, n_neck)
    # Engineering stress drops; true stress still rises but we show engineering
    # Drop follows concave-down parabola
    t2       = (eps_nk - eu) / max(ef - eu, 1e-9)
    # Fracture stress ~ 0.60–0.85 × Su (material dependent)
    frac_ratio = 0.60 + 0.15 * (1 - n)   # higher n → less drop
    Sf       = Su * frac_ratio
    sig_nk   = Su - (Su - Sf) * (t2 ** 0.7)

    # ── Assemble full curve ────────────────────────────────────────
    eps_all = np.concatenate([eps_el, eps_yk, eps_hd, eps_nk])
    sig_all = np.concatenate([sig_el, sig_yk, sig_hd, sig_nk])

    # ── Applied stress marker ─────────────────────────────────────
    # Clamp to fracture
    applied_stress_MPa = min(applied_stress_MPa, Su * 0.999)
    # Find corresponding strain on the curve
    idx = np.searchsorted(sig_all, applied_stress_MPa)
    idx = min(idx, len(eps_all) - 1)
    applied_eps = eps_all[idx]

    key = {
        "O": (0, 0),
        "A": (ey, Sy),            # Yield point
        "D": (eu, Su),            # Ultimate strength
        "E": (ef, sig_nk[-1]),    # Fracture
        "applied": (applied_eps, applied_stress_MPa),
        "Sy": Sy,
        "Su": Su,
        "E_mod": mat["E"],        # GPa
        "ey": ey,
        "eu": eu,
        "ef": ef,
    }
    return eps_all, sig_all, key


# ─────────────────────────────────────────────────────────────────────────────
#  GUI APPLICATION
# ─────────────────────────────────────────────────────────────────────────────

class StressStrainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Stress–Strain Simulator — Engineering Materials")
        self.root.configure(bg=COLORS["bg_dark"])
        self.root.geometry("1280x860")
        self.root.minsize(1100, 720)

        self._build_ui()
        self._plot_welcome()

    # ── UI Layout ──────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header bar ────────────────────────────────────────────────────
        hdr = tk.Frame(self.root, bg="#0D1525", height=58)
        hdr.pack(fill="x", side="top")
        hdr.pack_propagate(False)

        tk.Label(hdr, text="⚙  STRESS–STRAIN SIMULATOR",
                 bg="#0D1525", fg=COLORS["accent"],
                 font=("Courier New", 16, "bold")).pack(side="left", padx=20, pady=14)

        tk.Label(hdr, text="Engineering Materials Lab  |  200 Materials",
                 bg="#0D1525", fg=COLORS["text_sec"],
                 font=("Courier New", 10)).pack(side="right", padx=20)

        # ── Main area ─────────────────────────────────────────────────────
        main = tk.Frame(self.root, bg=COLORS["bg_dark"])
        main.pack(fill="both", expand=True, padx=10, pady=8)

        # Left panel
        left = tk.Frame(main, bg=COLORS["bg_panel"], width=300,
                        highlightbackground=COLORS["border"], highlightthickness=1)
        left.pack(side="left", fill="y", padx=(0, 8))
        left.pack_propagate(False)

        self._build_left_panel(left)

        # Right: plot area
        right = tk.Frame(main, bg=COLORS["bg_dark"])
        right.pack(side="left", fill="both", expand=True)
        self._build_plot_area(right)

    def _section(self, parent, title):
        f = tk.Frame(parent, bg=COLORS["bg_panel"])
        f.pack(fill="x", padx=12, pady=(14, 2))
        tk.Label(f, text=title.upper(), bg=COLORS["bg_panel"],
                 fg=COLORS["accent"], font=("Courier New", 9, "bold")).pack(anchor="w")
        tk.Frame(parent, bg=COLORS["border"], height=1).pack(fill="x", padx=12, pady=2)
        return f

    def _labelled_entry(self, parent, label, default, unit):
        frame = tk.Frame(parent, bg=COLORS["bg_panel"])
        frame.pack(fill="x", padx=12, pady=4)
        tk.Label(frame, text=label, bg=COLORS["bg_panel"],
                 fg=COLORS["text_sec"], font=("Courier New", 9)).pack(anchor="w")
        row = tk.Frame(frame, bg=COLORS["bg_panel"])
        row.pack(fill="x")
        var = tk.StringVar(value=default)
        ent = tk.Entry(row, textvariable=var, bg=COLORS["bg_card"],
                       fg=COLORS["text_prim"], font=("Courier New", 11),
                       insertbackground=COLORS["accent"],
                       relief="flat", bd=6, width=14)
        ent.pack(side="left", fill="x", expand=True)
        tk.Label(row, text=unit, bg=COLORS["bg_panel"],
                 fg=COLORS["accent3"], font=("Courier New", 9, "bold"),
                 width=6).pack(side="left")
        return var

    def _build_left_panel(self, parent):
        # Scrollable frame via canvas
        canvas = tk.Canvas(parent, bg=COLORS["bg_panel"],
                            highlightthickness=0, bd=0)
        scrollbar = tk.Scrollbar(parent, orient="vertical",
                                  command=canvas.yview)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        canvas.configure(yscrollcommand=scrollbar.set)

        inner = tk.Frame(canvas, bg=COLORS["bg_panel"])
        canvas.create_window((0, 0), window=inner, anchor="nw", width=285)

        def _on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        inner.bind("<Configure>", _on_frame_configure)

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # ── Section: Material ─────────────────────────────────────────────
        self._section(inner, "① Select Material")

        # Search box
        sf = tk.Frame(inner, bg=COLORS["bg_panel"])
        sf.pack(fill="x", padx=12, pady=(6, 2))
        tk.Label(sf, text="🔍 Search:", bg=COLORS["bg_panel"],
                 fg=COLORS["text_sec"], font=("Courier New", 9)).pack(anchor="w")
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self._filter_materials)
        tk.Entry(sf, textvariable=self.search_var, bg=COLORS["bg_card"],
                 fg=COLORS["text_prim"], font=("Courier New", 10),
                 insertbackground=COLORS["accent"],
                 relief="flat", bd=5).pack(fill="x")

        # Listbox
        lb_frame = tk.Frame(inner, bg=COLORS["bg_panel"])
        lb_frame.pack(fill="x", padx=12, pady=4)
        self.mat_list = tk.Listbox(lb_frame, bg=COLORS["bg_card"],
                                    fg=COLORS["text_prim"],
                                    selectbackground=COLORS["accent"],
                                    selectforeground="#000000",
                                    font=("Courier New", 9),
                                    height=10, bd=0, highlightthickness=0,
                                    activestyle="none")
        lb_sb = tk.Scrollbar(lb_frame, orient="vertical",
                              command=self.mat_list.yview)
        self.mat_list.config(yscrollcommand=lb_sb.set)
        lb_sb.pack(side="right", fill="y")
        self.mat_list.pack(fill="x")

        self.all_materials = sorted(MATERIALS.keys())
        self._populate_listbox(self.all_materials)
        self.mat_list.selection_set(
            self.all_materials.index("Steel 1045 (Medium Carbon)"))
        self.mat_list.see(self.mat_list.curselection()[0])

        # ── Section: Inputs ───────────────────────────────────────────────
        self._section(inner, "② Applied Load")

        self.force_var = self._labelled_entry(inner, "Force", "50000", "N")
        self.area_var  = self._labelled_entry(inner, "Cross-section Area", "100", "mm²")

        # Computed stress display
        cf = tk.Frame(inner, bg=COLORS["bg_card"],
                      highlightbackground=COLORS["accent3"],
                      highlightthickness=1)
        cf.pack(fill="x", padx=12, pady=8)
        tk.Label(cf, text="Computed Applied Stress",
                 bg=COLORS["bg_card"], fg=COLORS["text_sec"],
                 font=("Courier New", 8)).pack(pady=(6, 0))
        self.stress_display = tk.Label(cf, text="500.00 MPa",
                                       bg=COLORS["bg_card"], fg=COLORS["accent"],
                                       font=("Courier New", 15, "bold"))
        self.stress_display.pack(pady=(0, 6))

        # Auto-update stress display
        self.force_var.trace("w", self._update_stress_display)
        self.area_var.trace("w",  self._update_stress_display)

        # ── Section: Generate ─────────────────────────────────────────────
        self._section(inner, "③ Generate")

        btn = tk.Button(inner, text="▶  GENERATE CURVE",
                        bg=COLORS["accent"], fg="#000000",
                        font=("Courier New", 11, "bold"),
                        relief="flat", bd=0, pady=10, cursor="hand2",
                        command=self._generate)
        btn.pack(fill="x", padx=12, pady=8)

        # Hover effect
        btn.bind("<Enter>", lambda e: btn.config(bg="#00FFCC"))
        btn.bind("<Leave>", lambda e: btn.config(bg=COLORS["accent"]))

        # ── Section: Material Properties readout ──────────────────────────
        self._section(inner, "Material Properties")
        self.props_frame = tk.Frame(inner, bg=COLORS["bg_panel"])
        self.props_frame.pack(fill="x", padx=12, pady=4)
        self._update_props_display("Steel 1045 (Medium Carbon)")

        # Bind listbox selection to update props
        self.mat_list.bind("<<ListboxSelect>>", self._on_mat_select)

        # ── Section: Legend ───────────────────────────────────────────────
        self._section(inner, "Categories")
        leg_frame = tk.Frame(inner, bg=COLORS["bg_panel"])
        leg_frame.pack(fill="x", padx=12, pady=4)
        for cat, col in CAT_COLORS.items():
            row = tk.Frame(leg_frame, bg=COLORS["bg_panel"])
            row.pack(fill="x", pady=1)
            tk.Canvas(row, width=12, height=12, bg=col,
                      highlightthickness=0, bd=0).pack(side="left", padx=(0, 6))
            tk.Label(row, text=cat.title(), bg=COLORS["bg_panel"],
                     fg=COLORS["text_sec"], font=("Courier New", 8)).pack(side="left")

        # Padding
        tk.Frame(inner, bg=COLORS["bg_panel"], height=20).pack()

    def _build_plot_area(self, parent):
        # Toolbar frame
        tf = tk.Frame(parent, bg=COLORS["bg_dark"])
        tf.pack(fill="x")

        # Matplotlib figure
        self.fig, self.ax = plt.subplots(figsize=(9, 6.5),
                                          facecolor=COLORS["bg_dark"])
        self.ax.set_facecolor(COLORS["bg_panel"])
        self.fig.subplots_adjust(left=0.10, right=0.97, top=0.93, bottom=0.10)

        self.canvas = FigureCanvasTkAgg(self.fig, master=parent)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        toolbar = NavigationToolbar2Tk(self.canvas, tf)
        toolbar.config(bg=COLORS["bg_dark"])
        toolbar.update()

        # Status bar
        self.status_var = tk.StringVar(value="Select a material and click Generate Curve")
        status = tk.Label(parent, textvariable=self.status_var,
                          bg="#0D1525", fg=COLORS["text_sec"],
                          font=("Courier New", 9), anchor="w")
        status.pack(fill="x", side="bottom")

    # ── Helper methods ─────────────────────────────────────────────────────

    def _populate_listbox(self, items):
        self.mat_list.delete(0, "end")
        for m in items:
            self.mat_list.insert("end", m)

    def _filter_materials(self, *args):
        query = self.search_var.get().lower()
        filtered = [m for m in self.all_materials if query in m.lower()]
        self._populate_listbox(filtered)

    def _get_selected_material(self):
        sel = self.mat_list.curselection()
        if not sel:
            return None
        return self.mat_list.get(sel[0])

    def _on_mat_select(self, event):
        mat = self._get_selected_material()
        if mat:
            self._update_props_display(mat)

    def _update_props_display(self, mat_name):
        for w in self.props_frame.winfo_children():
            w.destroy()
        m = MATERIALS[mat_name]
        rows = [
            ("Young's Modulus", f"{m['E']} GPa"),
            ("Yield Strength", f"{m['Sy']} MPa" if m['Sy'] else "Brittle"),
            ("Ultimate Strength", f"{m['Su']} MPa"),
            ("Fracture Strain", f"{m['ef']*100:.1f}%"),
            ("Hardening exp. n", f"{m['n']}"),
            ("Category", m['cat'].title()),
        ]
        for k, v in rows:
            r = tk.Frame(self.props_frame, bg=COLORS["bg_panel"])
            r.pack(fill="x", pady=1)
            tk.Label(r, text=k, bg=COLORS["bg_panel"],
                     fg=COLORS["text_sec"], font=("Courier New", 8),
                     width=16, anchor="w").pack(side="left")
            tk.Label(r, text=v, bg=COLORS["bg_panel"],
                     fg=COLORS["accent"], font=("Courier New", 8, "bold"),
                     anchor="w").pack(side="left")

    def _update_stress_display(self, *args):
        try:
            F = float(self.force_var.get())
            A = float(self.area_var.get())
            if A <= 0:
                raise ValueError
            sigma = (F / A)   # N/mm² = MPa
            self.stress_display.config(text=f"{sigma:.2f} MPa",
                                       fg=COLORS["accent"])
        except Exception:
            self.stress_display.config(text="Invalid Input",
                                       fg=COLORS["accent2"])

    # ── Plot ───────────────────────────────────────────────────────────────

    def _plot_welcome(self):
        self.ax.clear()
        self.ax.set_facecolor(COLORS["bg_panel"])
        self.ax.text(0.5, 0.5,
                     "Select a material\nand click  ▶ GENERATE CURVE",
                     transform=self.ax.transAxes,
                     ha="center", va="center",
                     color=COLORS["text_sec"],
                     fontsize=16, fontfamily="monospace",
                     alpha=0.5)
        self.ax.axis("off")
        self.canvas.draw()

    def _generate(self):
        mat_name = self._get_selected_material()
        if not mat_name:
            messagebox.showwarning("No Material", "Please select a material from the list.")
            return
        try:
            F = float(self.force_var.get())
            A = float(self.area_var.get())
            if A <= 0 or F <= 0:
                raise ValueError("Values must be positive.")
        except ValueError as e:
            messagebox.showerror("Input Error",
                                  f"Invalid input: {e}\n"
                                  "Force must be in N, Area in mm².")
            return

        sigma_applied = F / A   # MPa
        eps, sig, kp = generate_stress_strain(mat_name, sigma_applied)
        self._draw_curve(mat_name, eps, sig, kp, sigma_applied)

        self.status_var.set(
            f"Material: {mat_name}  |  Applied: {sigma_applied:.1f} MPa  |  "
            f"E = {kp['E_mod']} GPa  |  Sy = {kp['Sy']:.0f} MPa  |  Su = {kp['Su']:.0f} MPa"
        )

    def _draw_curve(self, mat_name, eps, sig, kp, sigma_applied):
        self.ax.clear()
        self.ax.set_facecolor(COLORS["bg_panel"])

        mat  = MATERIALS[mat_name]
        cat  = mat["cat"]
        col  = CAT_COLORS.get(cat, COLORS["accent"])
        ey   = kp["ey"]
        eu   = kp["eu"]
        ef_  = kp["ef"]
        Sy   = kp["Sy"]
        Su   = kp["Su"]

        # ── Region masks ──────────────────────────────────────────────────
        mask_el = eps <= ey * 1.05
        mask_pl = (eps > ey * 1.05) & (eps <= eu)
        mask_nk = eps > eu

        # ── Subtle shaded fills (keep visual depth, non-distracting) ─────
        self.ax.fill_between(eps[mask_el], 0, sig[mask_el],
                             alpha=0.18, color=COLORS["elastic_line"],
                             zorder=1)
        self.ax.fill_between(eps[mask_pl | mask_nk], 0,
                             sig[mask_pl | mask_nk],
                             alpha=0.08, color=COLORS["accent2"], zorder=1)

        # ── Curve segments ────────────────────────────────────────────────
        self.ax.plot(eps[mask_el], sig[mask_el],
                     color=COLORS["elastic_line"], lw=2.8, zorder=4,
                     label="Elastic Region")
        self.ax.plot(eps[mask_pl], sig[mask_pl],
                     color=COLORS["accent2"], lw=2.8, zorder=4,
                     label="Strain Hardening")
        self.ax.plot(eps[mask_nk], sig[mask_nk],
                     color=COLORS["fracture_line"], lw=2.8, zorder=4,
                     label="Necking / Fracture")

        # ── Key point markers — clean dots only, label beside each ────────
        x_range = ef_ if ef_ > 0 else 0.01
        dx = x_range * 0.03
        dy = Su * 0.05

        def mark(ex, sy, label, col, x_off, y_off, ha="left"):
            self.ax.scatter([ex], [sy], s=72, color=col,
                            zorder=6, edgecolors="white", linewidths=0.8)
            self.ax.annotate(
                label,
                xy=(ex, sy),
                xytext=(ex + x_off, sy + y_off),
                color=col,
                fontsize=9, fontfamily="monospace", fontweight="bold",
                ha=ha,
                arrowprops=dict(arrowstyle="-", color=col,
                                lw=0.8, alpha=0.6),
                zorder=7,
            )

        # O — origin (small dot, minimal label)
        self.ax.scatter([0], [0], s=50, color=COLORS["text_sec"],
                        zorder=6, edgecolors="white", linewidths=0.5)
        self.ax.text(dx * 0.8, Su * 0.03, "O",
                     color=COLORS["text_sec"], fontsize=9,
                     fontfamily="monospace", fontweight="bold", zorder=7)

        # A — Yield point  (label goes right + up)
        mark(ey, Sy,
             f"A  Yield Point\n    {Sy:.0f} MPa",
             COLORS["elastic_line"],
             dx * 3, dy * 1.2)

        # D — Ultimate strength  (label goes left + up, avoids overlap)
        mark(eu, Su,
             f"D  Ultimate Strength\n    {Su:.0f} MPa",
             COLORS["accent2"],
             -dx * 14, dy * 1.3, ha="left")

        # E — Fracture  (label goes right + down)
        frac_sig = sig[-1]
        mark(ef_, frac_sig,
             f"E  Fracture\n    ε = {ef_*100:.1f}%",
             COLORS["fracture_line"],
             dx * 2, -dy * 3.0)

        # ── Applied stress line + marker ──────────────────────────────────
        if 0 < sigma_applied < Su:
            self.ax.axhline(sigma_applied, color=COLORS["stress_line"],
                            lw=1.0, ls="--", alpha=0.7, zorder=3)
            app_eps = kp["applied"][0]
            self.ax.scatter([app_eps], [sigma_applied],
                            s=110, color=COLORS["stress_line"],
                            marker="D", zorder=7,
                            edgecolors="white", linewidths=0.8)
            # Label on the right Y-axis edge — no arrow, no clutter
            self.ax.text(ef_ * 1.06, sigma_applied,
                         f"{sigma_applied:.0f} MPa",
                         color=COLORS["stress_line"],
                         fontsize=8.5, fontfamily="monospace",
                         va="center", ha="left", zorder=7)

            # Zone badge — bottom right, compact
            zone = ("ELASTIC ZONE  ✓" if sigma_applied < Sy
                    else "PLASTIC ZONE  !")
            zone_col = COLORS["elastic_line"] if sigma_applied < Sy else COLORS["accent2"]
            self.ax.text(0.985, 0.04, zone,
                         transform=self.ax.transAxes,
                         ha="right", va="bottom", color=zone_col,
                         fontsize=8.5, fontfamily="monospace",
                         fontweight="bold",
                         bbox=dict(boxstyle="round,pad=0.35",
                                   facecolor=COLORS["bg_dark"],
                                   edgecolor=zone_col, alpha=0.85),
                         zorder=8)

        elif sigma_applied >= Su:
            self.ax.text(0.985, 0.04, "⚠  EXCEEDS ULTIMATE STRENGTH",
                         transform=self.ax.transAxes,
                         ha="right", va="bottom",
                         color=COLORS["fracture_line"],
                         fontsize=8.5, fontfamily="monospace",
                         fontweight="bold",
                         bbox=dict(boxstyle="round,pad=0.35",
                                   facecolor=COLORS["bg_dark"],
                                   edgecolor=COLORS["fracture_line"],
                                   alpha=0.85),
                         zorder=8)

        # ── Axes formatting ────────────────────────────────────────────────
        self.ax.set_xlabel("Engineering Strain  ε  (mm/mm)",
                           color=COLORS["text_prim"],
                           fontsize=11, fontfamily="monospace",
                           labelpad=8)
        self.ax.set_ylabel("Engineering Stress  σ  (MPa)",
                           color=COLORS["text_prim"],
                           fontsize=11, fontfamily="monospace",
                           labelpad=8)
        self.ax.set_title(f"Stress–Strain Curve  ·  {mat_name}",
                          color=col, fontsize=13,
                          fontfamily="monospace", fontweight="bold",
                          pad=12)

        self.ax.tick_params(colors=COLORS["text_sec"],
                            labelsize=9, which="both")
        for spine in self.ax.spines.values():
            spine.set_edgecolor(COLORS["border"])

        self.ax.set_xlim(left=0, right=ef_ * 1.08)
        self.ax.set_ylim(bottom=0, top=Su * 1.18)

        self.ax.grid(True, which="major", color=COLORS["grid"],
                     lw=0.7, alpha=0.8)
        self.ax.grid(True, which="minor", color=COLORS["grid"],
                     lw=0.3, alpha=0.4)
        self.ax.minorticks_on()
        self.ax.set_axisbelow(True)

        # ── Legend ────────────────────────────────────────────────────────
        self.ax.legend(loc="upper right",
                       facecolor=COLORS["bg_card"],
                       edgecolor=COLORS["border"],
                       labelcolor=COLORS["text_prim"],
                       fontsize=9,
                       prop={"family": "monospace", "size": 9})

        self.fig.patch.set_facecolor(COLORS["bg_dark"])
        self.canvas.draw()


# ─────────────────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()

    # Try to set a better font rendering
    try:
        from tkinter import font
        default_font = font.nametofont("TkDefaultFont")
        default_font.configure(family="Courier New", size=9)
    except Exception:
        pass

    app = StressStrainApp(root)
    root.mainloop()


# ══════════════════════════════════════════════════════════════════════════════
#  EDUCATIONAL NOTES
# ══════════════════════════════════════════════════════════════════════════════
#
#  STRESS (σ):
#    The internal force per unit area within a material resisting external loads.
#    σ = F / A   (units: N/mm² = MPa)
#    Think of it as "how hard is the material being squeezed/pulled per mm²"
#
#  STRAIN (ε):
#    The fractional deformation — how much the material stretches relative
#    to its original length.   ε = ΔL / L₀   (dimensionless, mm/mm)
#
#  YOUNG'S MODULUS (E):
#    The stiffness of the material in the elastic range.
#    E = σ / ε   (Hooke's Law)   units: GPa
#    Tungsten is extremely stiff (411 GPa); rubber is ~0.001 GPa.
#    Steels cluster around 200 GPa, aluminium at ~70 GPa, titanium ~110 GPa.
#
#  YIELD STRENGTH (σ_y):
#    Stress at which plastic (permanent) deformation begins.
#    Below this: remove the load → material springs back.
#    Above this: permanent deformation remains.
#
#  ULTIMATE TENSILE STRENGTH (σ_u):
#    Peak engineering stress the material can withstand.
#    At this point, necking begins in ductile metals.
#
#  MODULUS OF RESILIENCE:
#    Energy stored per unit volume in the elastic region = σ_y² / (2E)
#    High resilience → good spring / energy-storage material.
#
#  MODULUS OF TOUGHNESS:
#    Total energy absorbed to fracture = area under the full curve.
#    Ductile materials (stainless steel, Cu) absorb far more energy than
#    brittle ones (gray cast iron, high-carbon steel).
#
#  WHY DO MATERIALS BEHAVE DIFFERENTLY?
#    Atomic bonding: Metallic bonds in W are much stronger than in Pb.
#    Crystal structure: FCC metals (Cu, Al, Ni, Au) slip easily → ductile.
#    BCC metals (Fe, Cr) are stiffer; HCP (Zn, Mg, Ti) have fewer slip planes.
#    Heat treatment changes dislocation density → yield point shifts.
#    Alloying pins dislocations → harder, stronger, often less ductile.
#
# ══════════════════════════════════════════════════════════════════════════════
# Stress-Strain Curve Simulator

## Overview
An interactive desktop application that generates realistic stress-strain curves for 200+ engineering materials. Built for educational purposes to help students understand mechanical behavior of materials under tensile loading.

## Features
- 200+ real engineering materials (steels, aluminium, titanium, copper, nickel alloys, etc.)
- Interactive GUI with search functionality
- Real-time stress calculation (σ = F/A)
- 5-region curve modeling:
  - Elastic region (Hooke's Law)
  - Yield transition
  - Strain hardening (power law)
  - Necking region
  - Fracture point
- Key point markers (Yield, Ultimate, Fracture)
- Zone indicator (Elastic / Plastic)

## Technologies Used
- Python 3.x
- Tkinter (GUI)
- Matplotlib (Plotting)
- NumPy (Computations)

## Sample Output

| Material | Force (N) | Area (mm²) | Applied Stress | Zone |
|----------|-----------|------------|----------------|------|
| Steel 1045 | 50,000 | 100 | 500 MPa | Elastic |
| Aluminium 6061-T6 | 20,000 | 100 | 200 MPa | Elastic |

## How to Run

Prerequisites:
pip install numpy matplotlib

Run the Application:
python stress_strain_simulator.py

## Project Structure
stress-strain-simulator/
├── stress_strain_simulator.py   # Main application code
├── README.md                     # Project documentation
└── screenshots/                  # Output images

## Physics Model
- Elastic Region: σ = E × ε (Hooke's Law)
- Yield Point: Transition from elastic to plastic deformation
- Strain Hardening: σ = Sy + (Su - Sy) × t^(1/(1+4n))
- Necking: Post-ultimate stress drop to fracture

## Material Database Includes

| Category | Count | Examples |
|----------|-------|----------|
| Carbon & Alloy Steels | 60+ | 1045, 4140, 4340, A36 |
| Stainless Steels | 15+ | 304, 316, 17-4 PH |
| Aluminium Alloys | 25+ | 6061-T6, 7075-T6 |
| Titanium Alloys | 10+ | Grade 5 (Ti-6Al-4V) |
| Copper & Alloys | 20+ | Brass, Bronze |
| Nickel Superalloys | 15+ | Inconel 718, Monel |
| Others | 55+ | Cast iron, Magnesium, Zinc |

## Author
Muhammad Muneeb
Department of Metallurgy and Materials Engineering

## Date
May 2026

## License
This project is for educational/academic purposes.

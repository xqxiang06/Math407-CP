# Math 407 Computer Project

USC Math 407 (Probability Theory), Fall 2026.
Assignment: [CompProj-instruction.pdf](CompProj-instruction.pdf)

```
problem1/   Python: uniform sampling on the sphere, Monte Carlo area estimation
problem2/   C++17: binary sequence generators and randomness tests
```

## Setup

```bash
git clone https://github.com/xqxiang06/Math407-CP.git
cd Math407-CP
```

## Problem 1: Sampling on the sphere

**Method.** Longitude θ ~ Uniform(0, 2π) and height z = cos φ ~ Uniform(−1, 1),
from the inverse-CDF method on the polar-angle density sin φ / 2.

**Requirements:** Python 3, numpy, matplotlib, geopandas, shapely ≥ 2.0

**Map data** (not tracked; download from [Natural Earth](https://www.naturalearthdata.com),
1:50m, into `problem1/data/`):
- `ne_50m_admin_0_countries.zip` (Cultural → Admin 0 – Countries)
- `ne_50m_antarctic_ice_shelves_polys.zip` (Physical → Antarctic Ice Shelves)

```bash
cd problem1
python sphereSam.py    # (a) 1000 uniform points → sphere_1000.png
python geoMap.py       # (b) area estimates, hit map, convergence study
```

| Output | Contents |
|---|---|
| `sphere_1000.png` | 1000 uniform points on the unit sphere |
| `hits_map.png` | sampled points colored by region hit |
| `convergence.png` | relative error vs. N, showing the 1/√N rate |

<p align="center">
  <img src="problem1/sphere_1000.png" width="300" alt="1000 uniform points on the unit sphere">
  <img src="problem1/hits_map.png" width="560" alt="Sample points colored by region hit">
</p>

## Problem 2: Randomness tests

**Build:**
```bash
cd problem2
make             # builds gen, randtest, rank_check
```

**Generate sequences** (`num_bits` = length of the output):
```bash
./gen champ  100000000 champ_1e8.txt     # Champernowne: 0 1 10 11 100 ...
./gen primes 100000000 primes_1e8.txt    # Copeland–Erdős: 0 1 10 11 101 ...
head -c 12500000 /dev/urandom | xxd -b -c 1 | awk '{printf "%s", $2}' > random_1e8.txt
```

**Own tests** (frequency/monobit and 32×32 binary matrix rank, after NIST SP 800-22):
```bash
./randtest champ_1e8.txt
./rank_check     # checks rank_gf2 against hand-worked examples
```

**NIST STS 2.1.2** ([download and documentation](https://csrc.nist.gov/projects/random-bit-generation/documentation-and-software); built separately): `./assess 1000000`, 100 bitstreams, ASCII input.
Summary reports are in `nist_results/`. The frequency and rank p-values from `randtest`
match NIST's on the same 10⁶-bit stream.

## Summary of results

- **Problem 1:** Africa ≈ 30.0 million km². Antarctica ≈ 12.3 million km² for land only,
  ≈ 13.7 with ice shelves. Random error falls like 1/√N; the remaining gap is systematic
  (map resolution, how each continent is defined).
- **Problem 2:** the `/dev/urandom` control passes the NIST suite. Champernowne and
  Copeland–Erdős fail almost every test. Both are normal numbers, but their bias of
  1/(2k) and 1/k (k = digits per number) shrinks only like 1/log n, so it is still
  easy to detect after 10⁸ bits.
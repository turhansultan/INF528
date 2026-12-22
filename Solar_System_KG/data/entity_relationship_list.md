# Flat Entity and Relationship List — The Solar System (Final Project — Scaled LPG)

**Topic:** The Solar System (*Le Système Solaire*)  
**Author:** Seyit Bilal Çelik (17411007)  
**Source Corpus:** `data/source_text.md` (expanded verbatim English Wikipedia corpus; 36/36 entities verified)  
**LPG Totals (before RDFS ontology, inference, and Wikidata enrichment):** **36 domain nodes**, **59 explicit relationships** *(1-person project minimum: ≥25 nodes, ≥40 relationships)*

---

## 1. Entities (36 Domain Nodes across 6 Labels)

### `:Star` (1)
1. **Sun** (`spectral_type: G2V`, `diameter_km: 1392700`, `mass_earth: 332950.0`, `age_billion_years: 4.6`)

### `:Planet` (8)
2. **Mercury** (`Terrestrial`, order `1`, `0.39 AU`, `4879 km`, `88.0 d`, `has_rings: false`, `known_moons_total: 0`)
3. **Venus** (`Terrestrial`, order `2`, `0.72 AU`, `12104 km`, `224.7 d`, `has_rings: false`, `known_moons_total: 0`)
4. **Earth** (`Terrestrial`, order `3`, `1.00 AU`, `12742 km`, `365.25 d`, `has_rings: false`, `known_moons_total: 1`)
5. **Mars** (`Terrestrial`, order `4`, `1.52 AU`, `6779 km`, `687.0 d`, `has_rings: false`, `known_moons_total: 2`)
6. **Jupiter** (`Gas Giant`, order `5`, `5.20 AU`, `139820 km`, `4332.6 d`, `has_rings: true`, `known_moons_total: 115`)
7. **Saturn** (`Gas Giant`, order `6`, `9.58 AU`, `116460 km`, `10759.2 d`, `has_rings: true`, `known_moons_total: 293`)
8. **Uranus** (`Ice Giant`, order `7`, `19.20 AU`, `50724 km`, `30688.5 d`, `has_rings: true`, `known_moons_total: 29`)
9. **Neptune** (`Ice Giant`, order `8`, `30.05 AU`, `49244 km`, `60182.0 d`, `has_rings: true`, `known_moons_total: 16`)

### `:DwarfPlanet` (2)
10. **Ceres** (`2.77 AU`, `939 km`, `1680.0 d`, discovered `1801`)
11. **Pluto** (`39.48 AU`, `2377 km`, `90560.0 d`, discovered `1930`)

### `:Moon` (12)
12. **Moon** (`3474 km`, `27.3 d`, Earth's only natural satellite)
13. **Phobos** (`22.5 km`, `0.32 d`, discovered `1877`)
14. **Deimos** (`12.4 km`, `1.26 d`, discovered `1877`)
15. **Io** (`3643 km`, `1.77 d`, discovered `1610`)
16. **Europa** (`3122 km`, `3.55 d`, discovered `1610`)
17. **Ganymede** (`5268 km`, `7.15 d`, discovered `1610`)
18. **Callisto** (`4821 km`, `16.69 d`, discovered `1610`)
19. **Titan** (`5150 km`, `15.95 d`, discovered `1655`)
20. **Enceladus** (`504 km`, `1.37 d`, discovered `1789`)
21. **Rhea** (`1528 km`, `4.52 d`, discovered `1672`)
22. **Triton** (`2707 km`, `5.88 d`, discovered `1846`)
23. **Charon** (`1212 km`, `6.39 d`, discovered `1978`, largest moon of Pluto — *added in Final Project scaling*)

### `:Region` (4)
24. **Inner Solar System** (`0.3 - 2.0 AU`)
25. **Asteroid Belt** (`2.2 - 3.2 AU`)
26. **Outer Solar System** (`5.0 - 30.1 AU`)
27. **Kuiper Belt** (`30.0 - 50.0 AU`)

### `:SpaceMission` (9)
28. **Apollo 11** (`NASA`, launched `1969`, `Crewed Landing`)
29. **Mariner 10** (`NASA`, launched `1973`, `Flyby` — *added in Final Project scaling*)
30. **Voyager 1** (`NASA`, launched `1977`, `Flyby / Interstellar`)
31. **Voyager 2** (`NASA`, launched `1977`, `Grand Tour Flyby`)
32. **Galileo** (`NASA`, launched `1989`, `Orbiter` — *added in Final Project scaling*)
33. **Cassini-Huygens** (`NASA/ESA/ASI`, launched `1997`, `Orbiter / Lander`)
34. **MESSENGER** (`NASA`, launched `2004`, `Orbiter` — *added in Final Project scaling*)
35. **New Horizons** (`NASA`, launched `2006`, `Flyby`)
36. **Juno** (`NASA`, launched `2011`, `Orbiter`)

---

## 2. Explicit Relationships (59 Relationships across 4 Types)

### `ORBITS` (22)
- `Mercury -- ORBITS --> Sun`
- `Venus -- ORBITS --> Sun`
- `Earth -- ORBITS --> Sun`
- `Mars -- ORBITS --> Sun`
- `Jupiter -- ORBITS --> Sun`
- `Saturn -- ORBITS --> Sun`
- `Uranus -- ORBITS --> Sun`
- `Neptune -- ORBITS --> Sun`
- `Ceres -- ORBITS --> Sun`
- `Pluto -- ORBITS --> Sun`
- `Moon -- ORBITS --> Earth`
- `Phobos -- ORBITS --> Mars`
- `Deimos -- ORBITS --> Mars`
- `Io -- ORBITS --> Jupiter`
- `Europa -- ORBITS --> Jupiter`
- `Ganymede -- ORBITS --> Jupiter`
- `Callisto -- ORBITS --> Jupiter`
- `Titan -- ORBITS --> Saturn`
- `Enceladus -- ORBITS --> Saturn`
- `Rhea -- ORBITS --> Saturn`
- `Triton -- ORBITS --> Neptune`
- `Charon -- ORBITS --> Pluto`

### `LOCATED_IN` (10)
- `Mercury -- LOCATED_IN --> Inner Solar System`
- `Venus -- LOCATED_IN --> Inner Solar System`
- `Earth -- LOCATED_IN --> Inner Solar System`
- `Mars -- LOCATED_IN --> Inner Solar System`
- `Ceres -- LOCATED_IN --> Asteroid Belt`
- `Jupiter -- LOCATED_IN --> Outer Solar System`
- `Saturn -- LOCATED_IN --> Outer Solar System`
- `Uranus -- LOCATED_IN --> Outer Solar System`
- `Neptune -- LOCATED_IN --> Outer Solar System`
- `Pluto -- LOCATED_IN --> Kuiper Belt`

### `EXPLORED` (24)
- `Apollo 11 -- EXPLORED {year: 1969} --> Moon`
- `Mariner 10 -- EXPLORED {year: 1974} --> Venus`
- `Mariner 10 -- EXPLORED {year: 1974} --> Mercury`
- `Voyager 1 -- EXPLORED {year: 1979} --> Jupiter`
- `Voyager 1 -- EXPLORED {year: 1980} --> Saturn`
- `Voyager 1 -- EXPLORED {year: 1980} --> Titan`
- `Voyager 2 -- EXPLORED {year: 1979} --> Jupiter`
- `Voyager 2 -- EXPLORED {year: 1981} --> Saturn`
- `Voyager 2 -- EXPLORED {year: 1986} --> Uranus`
- `Voyager 2 -- EXPLORED {year: 1989} --> Neptune`
- `Voyager 2 -- EXPLORED {year: 1989} --> Triton`
- `Galileo -- EXPLORED {year: 1995} --> Jupiter`
- `Galileo -- EXPLORED {year: 1995} --> Io`
- `Galileo -- EXPLORED {year: 1996} --> Europa`
- `Galileo -- EXPLORED {year: 1996} --> Ganymede`
- `Galileo -- EXPLORED {year: 1996} --> Callisto`
- `Cassini-Huygens -- EXPLORED {year: 2004} --> Saturn`
- `Cassini-Huygens -- EXPLORED {year: 2005} --> Titan`
- `Cassini-Huygens -- EXPLORED {year: 2005} --> Enceladus`
- `MESSENGER -- EXPLORED {year: 2011} --> Mercury`
- `New Horizons -- EXPLORED {year: 2007} --> Jupiter`
- `New Horizons -- EXPLORED {year: 2015} --> Pluto`
- `New Horizons -- EXPLORED {year: 2015} --> Charon`
- `Juno -- EXPLORED {year: 2016} --> Jupiter`

### `NEXT_REGION` (3)
- `Inner Solar System -- NEXT_REGION --> Asteroid Belt`
- `Asteroid Belt -- NEXT_REGION --> Outer Solar System`
- `Outer Solar System -- NEXT_REGION --> Kuiper Belt`

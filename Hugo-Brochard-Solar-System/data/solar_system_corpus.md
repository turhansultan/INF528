# The Solar System and its moons

INF 528 · Final project · Solar System GraphRAG · Hugo Brochard  
Source corpus for the explicit graph · 21 December 2026

## 1. Which objects orbit the Sun?

A question about Pluto exposed a gap in the first version of this project. The graph knew about the Sun, eight planets and twelve moons. When asked which moons orbit Pluto, it returned an empty result. That result described the limits of the dataset. A reader could easily mistake it for a claim about Pluto itself.

This edition keeps those 21 objects and expands the scope to include five dwarf planets, more satellites, selected asteroids and comets, and two regions. It reconstructs the first dataset from the Assignment 4 Cypher file and checks the expanded text against the sources listed below. The original five-page text was unavailable. This file is the new source text for the project.

The Sun is the star at the centre of the system. In the simplified orbital model used here, planets, dwarf planets, asteroids and comets travel around the Sun. A moon has a more immediate host. For example, Europa travels around Jupiter while Jupiter travels around the Sun. This distinction makes it possible to ask separately about a moon's host and the star that the host orbits. [1, 2, 4]

The catalogue covers all eight planets and the five dwarf planets recognised in NASA's overview. The smaller bodies form a selection. The fifty satellite entries come from the 46 rows in the JPL physical parameters table used for this edition, supplemented by four satellites of other dwarf planets from NASA. A count of entries here is a count within the project. [2, 4, 5]

## 2. The eight planets

### Order and composition

Mercury, Venus, Earth and Mars occupy the first four positions outward from the Sun. Each has a solid surface. The classification used here groups them as terrestrial planets. Jupiter and Saturn belong to the gas giants. The last two positions belong to the ice giants Uranus and Neptune. [2]

In the following table, the order column gives the rank among planets only. Bodies of other kinds can lie between two consecutive planets. For example, Mars comes immediately before Jupiter in this ranking even though Ceres travels through the asteroid belt between them. [2, 6]

| Order | Planet | Type | Mean radius (km) | Mean diameter (km) |
| ---: | --- | --- | ---: | ---: |
| 1 | Mercury | Terrestrial | 2439.4 | 4879 |
| 2 | Venus | Terrestrial | 6051.8 | 12104 |
| 3 | Earth | Terrestrial | 6371.0084 | 12742 |
| 4 | Mars | Terrestrial | 3389.50 | 6779 |
| 5 | Jupiter | Gas Giant | 69911 | 139822 |
| 6 | Saturn | Gas Giant | 58232 | 116464 |
| 7 | Uranus | Ice Giant | 25362 | 50724 |
| 8 | Neptune | Ice Giant | 24622 | 49244 |

### Comparing sizes

The radii in the table come from JPL's mean-radius column. The reference sphere has the same volume as the planet. For this catalogue, doubling the mean radius and rounding once to the nearest kilometre gives the approximate mean diameter. This common definition matters for planets whose equatorial radius differs from their polar radius. The displayed numbers are estimates. Rounding a measurement to a kilometre does not guarantee kilometre-level accuracy. [3]

Earth provides a worked example. Twice 6371.0084 km gives 12742.0168 km, which rounds to 12742 km. Mars has a mean diameter of 6779 km. The two values can be compared directly because the units and the calculation are the same.

The Assignment 4 graph recorded 139820 km for Jupiter and 116460 km for Saturn. Applying the same JPL calculation to all eight planets changes these two values to 139822 and 116464 km. The other six rounded diameters stay the same. The original values remain in the previous submission.

### Following the planetary sequence

Moving outward from Earth to Neptune takes five steps in the planetary ranking. Mars follows Earth, Jupiter follows Mars, Saturn follows Jupiter, Uranus follows Saturn, and Neptune follows Uranus. This is an ordered sequence of neighbours. Every planet in the sequence orbits the Sun. Treating the step from Earth to Mars as an orbit would give the wrong physical interpretation.

## 3. The moons of the planets

A satellite's name, its host and its approximate mean radius identify the entries below. Names follow the English source names. In particular, the value “Moon” denotes Earth's own satellite. The word “moon” also describes the wider class of natural satellites. A search for a body by name must preserve that distinction. The numerical entries in this section and for Pluto come from the same JPL table. [4, 5]

### Earth and Mars

The Moon orbits Earth. Phobos and Deimos orbit Mars. Their sizes illustrate why a common unit is useful. Even the larger of the two Martian moons, Phobos, has a mean radius of only about 11 km. A sphere with the same mean radius as Earth's Moon would be over a hundred times larger in radius. [4, 5]

| Host | Moon | Mean radius (km) |
| --- | --- | ---: |
| Earth | Moon | 1737.4 |
| Mars | Phobos | 11.08 |
| Mars | Deimos | 6.2 |

### Jupiter

The four Galilean moons are Io, Europa, Ganymede and Callisto. The earlier graph contained precisely this group. Five further examples now appear alongside them. The distinction affects the answer to a question about Jupiter. Asking for the Galilean moons selects four bodies, while asking for every moon of Jupiter represented in this edition selects nine. [4, 5]

| Host | Moon | Mean radius (km) |
| --- | --- | ---: |
| Jupiter | Io | 1821.49 |
| Jupiter | Europa | 1560.80 |
| Jupiter | Ganymede | 2631.20 |
| Jupiter | Callisto | 2410.30 |
| Jupiter | Amalthea | 83.50 |
| Jupiter | Thebe | 49.30 |
| Jupiter | Adrastea | 8.20 |
| Jupiter | Metis | 21.50 |
| Jupiter | Himalia | 85.00 |

Ganymede is an instructive case for classification. Its mean radius exceeds Mercury's, yet Ganymede is a moon of Jupiter. Its host is essential to understanding its role in the system. A rule that classified objects using size alone would miss this distinction.

### Saturn

Titan and Enceladus were the two Saturnian moons in Assignment 4. The enlarged sample includes bodies of quite different sizes. Titan has a mean radius of about 2575 km. The smaller Pan has a mean radius of about 14 km. Both orbit Saturn. The same host connects these two records even though their physical dimensions differ considerably. [5]

| Host | Moon | Mean radius (km) |
| --- | --- | ---: |
| Saturn | Mimas | 198.20 |
| Saturn | Enceladus | 252.10 |
| Saturn | Tethys | 531.10 |
| Saturn | Dione | 561.40 |
| Saturn | Rhea | 763.50 |
| Saturn | Titan | 2574.76 |
| Saturn | Hyperion | 135.00 |
| Saturn | Iapetus | 734.30 |
| Saturn | Phoebe | 106.50 |
| Saturn | Janus | 89.2 |
| Saturn | Epimetheus | 58.2 |
| Saturn | Helene | 18.00 |
| Saturn | Atlas | 15.1 |
| Saturn | Prometheus | 43.1 |
| Saturn | Pandora | 40.6 |
| Saturn | Pan | 14.0 |

### Uranus and Neptune

Uranus hosts Ariel, Umbriel, Titania, Oberon and Miranda in this selection. The similar names Titan and Titania merit particular care. Titan orbits Saturn, and Titania orbits Uranus. A search for a name beginning with “Titan” can return both. A question asking for the host of Titan requires an exact name match.

Triton is the largest of the eight Neptunian moons in the table. It travels around Neptune in the opposite direction to Neptune's rotation. This is a property of its motion. The direction of the link from satellite to host remains the same for Triton as for any other moon. [4, 5]

| Host | Moon | Mean radius (km) |
| --- | --- | ---: |
| Uranus | Ariel | 578.9 |
| Uranus | Umbriel | 584.7 |
| Uranus | Titania | 788.9 |
| Uranus | Oberon | 761.4 |
| Uranus | Miranda | 235.8 |
| Neptune | Triton | 1352.60 |
| Neptune | Nereid | 170.00 |
| Neptune | Naiad | 29.00 |
| Neptune | Thalassa | 40.00 |
| Neptune | Despina | 74.00 |
| Neptune | Galatea | 79.00 |
| Neptune | Larissa | 96.00 |
| Neptune | Proteus | 208.00 |

## 4. Dwarf planets and their satellites

The five dwarf planets in this catalogue orbit the Sun. Like planets, they have enough self-gravity to become roughly round. The distinction used by the International Astronomical Union concerns whether an object has cleared its orbital neighbourhood. A dwarf planet shares that neighbourhood with a population of other bodies. Pluto was reclassified in 2006. It therefore has its own entry here and no ninth position in the sequence of planets. [2, 6]

### Ceres and the outer dwarf planets

Ceres belongs to the Main Asteroid Belt, the region between the orbits of Mars and Jupiter. It is the only dwarf planet in that region in this catalogue. NASA reports that Ceres has no moons. That positive statement from a source is stronger evidence than an empty list in a database. [4, 6]

Pluto, Haumea, Makemake and Eris belong to the broader Trans-Neptunian Region in this project. This grouping describes the scale of their orbits relative to Neptune's. It makes no claim about their positions on a particular date. Pluto, Haumea and Makemake are associated with the Kuiper Belt. Eris follows an orbit that extends far beyond the main belt of icy objects. The broader regional name accommodates this difference. [6, 7, 10, 11]

| Dwarf planet | Region | Approximate orbital period (Earth years) |
| --- | --- | ---: |
| Ceres | Main Asteroid Belt | 4.61 |
| Pluto | Trans-Neptunian Region | 247.92065 |
| Haumea | Trans-Neptunian Region | 284.81 |
| Makemake | Trans-Neptunian Region | 307.54 |
| Eris | Trans-Neptunian Region | 557.56 |

The periods use the sidereal orbital period column in the JPL table. Each describes a trip around the Sun measured against a distant reference frame. Ceres completes an orbit in fewer than five Earth years. The four more distant objects take centuries. Orbital period and rotation period describe different motions. A question about a year on a dwarf planet concerns the orbit. [3]

### Pluto and its five moons

Pluto hosts Charon, Nix, Hydra, Kerberos and Styx. Charon stands out. Its mean radius of 606 km is just over half Pluto's mean radius of 1188.3 km. Each of the other four moons has a mean radius below 20 km in the JPL table. For the purpose of a host lookup, the catalogue follows the convention in NASA's moon list and assigns all five satellites to Pluto. [3, 5, 8]

| Host | Moon | Mean radius (km) |
| --- | --- | ---: |
| Pluto | Charon | 606.0 |
| Pluto | Nix | 18.0 |
| Pluto | Hydra | 18.5 |
| Pluto | Kerberos | 6.0 |
| Pluto | Styx | 5.2 |

This case answers the opening question. A search limited to the eight planets would still miss Pluto. A search that allows both planets and dwarf planets as hosts can retrieve the five satellite names above. Charon also offers a second example of a two-step connection to the Sun, this time through a dwarf planet.

### Satellites of Haumea, Makemake and Eris

Haumea hosts two moons. Namaka travels on the inner orbit and Hi'iaka on the outer one. Makemake's satellite has the provisional designation S/2015 (136472) 1 and the nickname MK 2. Both refer to one object. Dysnomia orbits Eris. The four entries below supplement the JPL satellite selection. The catalogue leaves their radii unspecified. A missing measurement must stay out of numerical comparisons. [4, 9, 10, 12]

| Host | Moon | Identification note |
| --- | --- | --- |
| Haumea | Namaka | Inner satellite |
| Haumea | Hi'iaka | Outer satellite |
| Makemake | MK 2 | Provisional designation S/2015 (136472) 1 |
| Eris | Dysnomia | Satellite of Eris |

## 5. Asteroids, comets and regions

### Two bodies in the Main Asteroid Belt

Vesta and Psyche are the two asteroid examples in this collection. Both orbit the Sun and belong to the Main Asteroid Belt. Vesta is a differentiated body with a crust, mantle and core. Psyche is rich in metal. NASA also uses the name Psyche for the mission studying that asteroid. Here the name identifies the asteroid alone. [13–15]

A search for objects in the Main Asteroid Belt illustrates why the region deserves a separate entry. It brings together Ceres, Vesta and Psyche. Filtering that group by object type leaves two asteroids or one dwarf planet. Asking which body each of the three orbits leads to the Sun. A region groups bodies by location, whereas a host identifies the object they orbit.

### Two comets with different paths

The first comet is 1P/Halley, also called Halley's Comet. Its motion around the Sun is retrograde relative to Earth's orbital motion. One revolution takes about 76 years on average. Gravitational interactions with planets affect the interval between successive returns. A fixed interval would therefore be a poor basis for predicting an exact return date. [16]

The second comet is 67P/Churyumov-Gerasimenko. Its path around the Sun takes it across the orbital distances of Jupiter and Mars. Crossing a planet's orbital distance does not make a comet a moon of that planet. In this catalogue, both comets orbit the Sun and neither is assigned a permanent belt membership. [17]

| Body | Type | Direct host | Region recorded |
| --- | --- | --- | --- |
| Vesta | Asteroid | Sun | Main Asteroid Belt |
| Psyche | Asteroid | Sun | Main Asteroid Belt |
| 1P/Halley | Comet | Sun | — |
| 67P/Churyumov-Gerasimenko | Comet | Sun | — |

## 6. From the text to the graph

### What each link means

The tables identify the objects, measurements and host pairs used for the first graph. The descriptive passages provide context. Facts such as mission names and discovery dates are outside the initial extraction. An answer generated from Neo4j must stay within the values actually returned by its query.

| Link | Direction | Example | Expected count |
| --- | --- | --- | ---: |
| `ORBITS` | Body to its immediate host | Charon orbits Pluto | 67 |
| `HAS_MOON` | Host to satellite | Pluto has Charon | 50 |
| `NEXT_PLANET` | Planet to the next one outward | Earth precedes Mars | 7 |
| `IN_REGION` | Body to a named region | Ceres is in the Main Asteroid Belt | 7 |

Seventeen bodies orbit the Sun directly in this model. These are eight planets, five dwarf planets, two asteroids and two comets. Fifty moons orbit a planet or dwarf planet. Together these give 67 direct orbital links. The reverse link for each moon preserves the convention of Assignment 4 and allows a reader to start from either end of a host pair. These two directions encode one astronomical fact.

The inventory contains **70 nodes**. They consist of one star, eight planets, five dwarf planets, fifty moons, two asteroids, two comets and two regions. The four rows above account for **131 planned explicit relationships**. These counts exclude ontology classes, derived links and external enrichment. They are targets for a later database check.

The distinction between explicit facts and deductions is especially important for the Sun. The text supplies a direct host for Europa and another for Jupiter. A later rule can combine the two to infer an indirect connection between Europa and the Sun. No such shortcut belongs in the initial set of explicit links.

## Sources

The records below were consulted on 21 December 2026. Numbered references identify the source of each group of facts. Names, units and rounding follow the conventions stated in the relevant sections.

1. NASA Science, [Sun Facts](https://science.nasa.gov/sun/facts/).
2. NASA Science, [About the Planets](https://science.nasa.gov/solar-system/planets/).
3. NASA Jet Propulsion Laboratory, Solar System Dynamics, [Planetary Physical Parameters](https://ssd.jpl.nasa.gov/planets/phys_par.html). Mean radii for planets and sidereal orbital periods for dwarf planets.
4. NASA Science, [Moons Facts](https://science.nasa.gov/solar-system/moons/facts/).
5. NASA Jet Propulsion Laboratory, Solar System Dynamics, [Planetary Satellite Physical Parameters](https://ssd.jpl.nasa.gov/sats/phys_par/). Host, satellite name and mean radius for the 46 entries from Earth's Moon through Styx.
6. NASA Science, [Dwarf Planets](https://science.nasa.gov/dwarf-planets/).
7. NASA Science, [Pluto](https://science.nasa.gov/dwarf-planets/pluto/).
8. NASA Science, [Pluto Moons](https://science.nasa.gov/dwarf-planets/pluto/moons/).
9. NASA Science, [Haumea](https://science.nasa.gov/dwarf-planets/haumea/).
10. NASA Science, [Eris](https://science.nasa.gov/dwarf-planets/eris/).
11. NASA Science, [Kuiper Belt Facts](https://science.nasa.gov/solar-system/kuiper-belt/facts/).
12. NASA Science, [Makemake](https://science.nasa.gov/dwarf-planets/makemake/).
13. NASA Science, [Asteroid Facts](https://science.nasa.gov/solar-system/asteroids/facts/).
14. NASA Science, [4 Vesta](https://science.nasa.gov/solar-system/asteroids/4-vesta/).
15. NASA Science, [Psyche](https://science.nasa.gov/mission/psyche/).
16. NASA Science, [1P/Halley](https://science.nasa.gov/solar-system/comets/1p-halley/).
17. NASA Science, [67P/Churyumov-Gerasimenko](https://science.nasa.gov/solar-system/comets/67p-churyumov-gerasimenko/).

Project baseline · Hugo Brochard, [Solar System GraphRAG, Assignment 4](https://github.com/hugobrochardd/solar-system-graphrag), original LPG file `cypher/01_create_lpg.cypher` and project report. The baseline establishes which records and values have changed.

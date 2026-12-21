# Entity / relationship list (hand-built LPG)

92 nodes, 273 relationships of 21 types.

## Entities

### House (12)

- House Stark
- House Lannister
- House Baratheon
- House Greyjoy
- House Tyrell
- House Tully
- House Frey
- House Bolton
- House Arryn
- House Karstark
- House Umber
- House Tarth

### Location (18)

- Winterfell  (:Castle)
- Casterly Rock  (:Castle)
- King's Landing
- Dragonstone  (:Castle)
- Storm's End  (:Castle)
- Pyke  (:Castle)
- Highgarden  (:Castle)
- Riverrun  (:Castle)
- The Twins  (:Castle)
- The Dreadfort  (:Castle)
- Green Fork of the Trident
- Whispering Wood
- Harrenhal  (:Castle)
- The Eyrie  (:Castle)
- Karhold  (:Castle)
- Last Hearth  (:Castle)
- Evenfall Hall  (:Castle)
- Castle Black  (:Castle)

### Character (47)

- Joffrey Baratheon  (:King)
- Robb Stark  (:King)
- Stannis Baratheon  (:King)
- Renly Baratheon  (:King)
- Balon Greyjoy  (:King)
- Robert Baratheon
- Steffon Baratheon
- Tywin Lannister
- Jaime Lannister
- Cersei Lannister
- Tyrion Lannister
- Eddard Stark
- Catelyn Stark
- Walder Frey
- Roose Bolton
- Theon Greyjoy
- Davos Seaworth
- Margaery Tyrell
- Talisa Stark
- Sansa Stark
- Arya Stark
- Bran Stark
- Rickon Stark
- Hoster Tully
- Edmure Tully
- Brynden Tully
- Lysa Arryn
- Robin Arryn
- Tommen Baratheon
- Myrcella Baratheon
- Kevan Lannister
- Sandor Clegane
- Petyr Baelish
- Selyse Baratheon
- Shireen Baratheon
- Melisandre
- Brienne of Tarth
- Olenna Tyrell
- Mace Tyrell
- Loras Tyrell
- Yara Greyjoy
- Euron Greyjoy
- Ramsay Bolton
- Lothar Frey
- Black Walder Rivers
- Rickard Karstark
- Greatjon Umber

### Event (15)

- War of the Five Kings
- Death of Robert Baratheon
- Execution of Eddard Stark
- Assassination of Renly Baratheon
- Red Wedding  (:Wedding)
- Battle of the Green Fork  (:Battle)
- Battle of the Whispering Wood  (:Battle)
- Battle of the Blackwater  (:Battle)
- Sack of Winterfell  (:Battle)
- Battle of Winterfell  (:Battle)
- Siege of Riverrun  (:Battle:Siege)
- Purple Wedding  (:Wedding)
- Execution of Rickard Karstark
- Death of Balon Greyjoy
- Sacrifice of Shireen Baratheon

## Relationships

### MEMBER_OF (45)

- Joffrey Baratheon -- MEMBER_OF --> House Baratheon
- Robb Stark -- MEMBER_OF --> House Stark
- Stannis Baratheon -- MEMBER_OF --> House Baratheon
- Renly Baratheon -- MEMBER_OF --> House Baratheon
- Balon Greyjoy -- MEMBER_OF --> House Greyjoy
- Robert Baratheon -- MEMBER_OF --> House Baratheon
- Steffon Baratheon -- MEMBER_OF --> House Baratheon
- Tywin Lannister -- MEMBER_OF --> House Lannister
- Jaime Lannister -- MEMBER_OF --> House Lannister
- Cersei Lannister -- MEMBER_OF --> House Lannister
- Tyrion Lannister -- MEMBER_OF --> House Lannister
- Eddard Stark -- MEMBER_OF --> House Stark
- Catelyn Stark -- MEMBER_OF --> House Stark  `{'by': 'marriage'}`
- Catelyn Stark -- MEMBER_OF --> House Tully  `{'by': 'birth'}`
- Walder Frey -- MEMBER_OF --> House Frey
- Roose Bolton -- MEMBER_OF --> House Bolton
- Theon Greyjoy -- MEMBER_OF --> House Greyjoy
- Margaery Tyrell -- MEMBER_OF --> House Tyrell
- Talisa Stark -- MEMBER_OF --> House Stark  `{'by': 'marriage'}`
- Sansa Stark -- MEMBER_OF --> House Stark
- Arya Stark -- MEMBER_OF --> House Stark
- Bran Stark -- MEMBER_OF --> House Stark
- Rickon Stark -- MEMBER_OF --> House Stark
- Hoster Tully -- MEMBER_OF --> House Tully
- Edmure Tully -- MEMBER_OF --> House Tully
- Brynden Tully -- MEMBER_OF --> House Tully
- Lysa Arryn -- MEMBER_OF --> House Tully  `{'by': 'birth'}`
- Lysa Arryn -- MEMBER_OF --> House Arryn  `{'by': 'marriage'}`
- Robin Arryn -- MEMBER_OF --> House Arryn
- Tommen Baratheon -- MEMBER_OF --> House Baratheon
- Myrcella Baratheon -- MEMBER_OF --> House Baratheon
- Kevan Lannister -- MEMBER_OF --> House Lannister
- Selyse Baratheon -- MEMBER_OF --> House Baratheon  `{'by': 'marriage'}`
- Shireen Baratheon -- MEMBER_OF --> House Baratheon
- Brienne of Tarth -- MEMBER_OF --> House Tarth
- Olenna Tyrell -- MEMBER_OF --> House Tyrell  `{'by': 'marriage'}`
- Mace Tyrell -- MEMBER_OF --> House Tyrell
- Loras Tyrell -- MEMBER_OF --> House Tyrell
- Yara Greyjoy -- MEMBER_OF --> House Greyjoy
- Euron Greyjoy -- MEMBER_OF --> House Greyjoy
- Ramsay Bolton -- MEMBER_OF --> House Bolton  `{'note': 'legitimized by King Tommen'}`
- Lothar Frey -- MEMBER_OF --> House Frey
- Black Walder Rivers -- MEMBER_OF --> House Frey  `{'note': 'bastard son'}`
- Rickard Karstark -- MEMBER_OF --> House Karstark
- Greatjon Umber -- MEMBER_OF --> House Umber

### HEAD_OF (16)

- Steffon Baratheon -- HEAD_OF --> House Baratheon  `{'until': 'before the war'}`
- Robert Baratheon -- HEAD_OF --> House Baratheon  `{'until': 298}`
- Eddard Stark -- HEAD_OF --> House Stark  `{'until': 298}`
- Robb Stark -- HEAD_OF --> House Stark  `{'since': 298, 'until': 299}`
- Tywin Lannister -- HEAD_OF --> House Lannister  `{'until': 300}`
- Balon Greyjoy -- HEAD_OF --> House Greyjoy  `{'until': 'S6E2'}`
- Euron Greyjoy -- HEAD_OF --> House Greyjoy  `{'since': 'S6E5', 'note': 'elected at the Kingsmoot'}`
- Mace Tyrell -- HEAD_OF --> House Tyrell
- Hoster Tully -- HEAD_OF --> House Tully  `{'until': 299}`
- Edmure Tully -- HEAD_OF --> House Tully  `{'since': 299}`
- Walder Frey -- HEAD_OF --> House Frey
- Roose Bolton -- HEAD_OF --> House Bolton  `{'until': 'S6E2'}`
- Ramsay Bolton -- HEAD_OF --> House Bolton  `{'since': 'S6E2'}`
- Robin Arryn -- HEAD_OF --> House Arryn  `{'note': 'Lysa Arryn ruled as regent'}`
- Rickard Karstark -- HEAD_OF --> House Karstark  `{'until': 299}`
- Greatjon Umber -- HEAD_OF --> House Umber

### SUCCEEDED (6)

- Joffrey Baratheon -- SUCCEEDED --> Robert Baratheon  `{'title': 'King on the Iron Throne'}`
- Tommen Baratheon -- SUCCEEDED --> Joffrey Baratheon  `{'title': 'King on the Iron Throne'}`
- Robb Stark -- SUCCEEDED --> Eddard Stark  `{'title': 'Lord of Winterfell'}`
- Edmure Tully -- SUCCEEDED --> Hoster Tully  `{'title': 'Lord of Riverrun'}`
- Ramsay Bolton -- SUCCEEDED --> Roose Bolton  `{'title': 'Lord of the Dreadfort'}`
- Euron Greyjoy -- SUCCEEDED --> Balon Greyjoy  `{'title': 'King of the Iron Islands'}`

### PARENT_OF (39)

- Steffon Baratheon -- PARENT_OF --> Robert Baratheon
- Steffon Baratheon -- PARENT_OF --> Stannis Baratheon
- Steffon Baratheon -- PARENT_OF --> Renly Baratheon
- Tywin Lannister -- PARENT_OF --> Jaime Lannister
- Tywin Lannister -- PARENT_OF --> Cersei Lannister
- Tywin Lannister -- PARENT_OF --> Tyrion Lannister
- Cersei Lannister -- PARENT_OF --> Joffrey Baratheon
- Robert Baratheon -- PARENT_OF --> Joffrey Baratheon  `{'note': 'legal (presumed) father'}`
- Eddard Stark -- PARENT_OF --> Robb Stark
- Catelyn Stark -- PARENT_OF --> Robb Stark
- Balon Greyjoy -- PARENT_OF --> Theon Greyjoy
- Jaime Lannister -- PARENT_OF --> Joffrey Baratheon  `{'note': 'biological father'}`
- Cersei Lannister -- PARENT_OF --> Tommen Baratheon
- Cersei Lannister -- PARENT_OF --> Myrcella Baratheon
- Jaime Lannister -- PARENT_OF --> Tommen Baratheon  `{'note': 'biological father'}`
- Jaime Lannister -- PARENT_OF --> Myrcella Baratheon  `{'note': 'biological father'}`
- Robert Baratheon -- PARENT_OF --> Tommen Baratheon  `{'note': 'legal (presumed) father'}`
- Robert Baratheon -- PARENT_OF --> Myrcella Baratheon  `{'note': 'legal (presumed) father'}`
- Eddard Stark -- PARENT_OF --> Sansa Stark
- Eddard Stark -- PARENT_OF --> Arya Stark
- Eddard Stark -- PARENT_OF --> Bran Stark
- Eddard Stark -- PARENT_OF --> Rickon Stark
- Catelyn Stark -- PARENT_OF --> Sansa Stark
- Catelyn Stark -- PARENT_OF --> Arya Stark
- Catelyn Stark -- PARENT_OF --> Bran Stark
- Catelyn Stark -- PARENT_OF --> Rickon Stark
- Hoster Tully -- PARENT_OF --> Catelyn Stark
- Hoster Tully -- PARENT_OF --> Edmure Tully
- Hoster Tully -- PARENT_OF --> Lysa Arryn
- Lysa Arryn -- PARENT_OF --> Robin Arryn
- Stannis Baratheon -- PARENT_OF --> Shireen Baratheon
- Selyse Baratheon -- PARENT_OF --> Shireen Baratheon
- Olenna Tyrell -- PARENT_OF --> Mace Tyrell
- Mace Tyrell -- PARENT_OF --> Margaery Tyrell
- Mace Tyrell -- PARENT_OF --> Loras Tyrell
- Balon Greyjoy -- PARENT_OF --> Yara Greyjoy
- Roose Bolton -- PARENT_OF --> Ramsay Bolton
- Walder Frey -- PARENT_OF --> Lothar Frey
- Walder Frey -- PARENT_OF --> Black Walder Rivers

### SIBLING_OF (3)

- Tywin Lannister -- SIBLING_OF --> Kevan Lannister
- Hoster Tully -- SIBLING_OF --> Brynden Tully
- Balon Greyjoy -- SIBLING_OF --> Euron Greyjoy

### MARRIED_TO (10)

- Robert Baratheon -- MARRIED_TO --> Cersei Lannister
- Eddard Stark -- MARRIED_TO --> Catelyn Stark
- Renly Baratheon -- MARRIED_TO --> Margaery Tyrell  `{'year': 299}`
- Joffrey Baratheon -- MARRIED_TO --> Margaery Tyrell  `{'year': 300, 'episode': 'S4E2'}`
- Robb Stark -- MARRIED_TO --> Talisa Stark  `{'episode': 'S2E10'}`
- Tyrion Lannister -- MARRIED_TO --> Sansa Stark  `{'episode': 'S3E8'}`
- Ramsay Bolton -- MARRIED_TO --> Sansa Stark  `{'episode': 'S5E6'}`
- Stannis Baratheon -- MARRIED_TO --> Selyse Baratheon
- Petyr Baelish -- MARRIED_TO --> Lysa Arryn  `{'episode': 'S4E5'}`
- Tommen Baratheon -- MARRIED_TO --> Margaery Tyrell  `{'episode': 'S5E3'}`

### SEATED_AT (12)

- House Stark -- SEATED_AT --> Winterfell
- House Lannister -- SEATED_AT --> Casterly Rock
- House Baratheon -- SEATED_AT --> Storm's End
- House Greyjoy -- SEATED_AT --> Pyke
- House Tyrell -- SEATED_AT --> Highgarden
- House Tully -- SEATED_AT --> Riverrun
- House Frey -- SEATED_AT --> The Twins
- House Bolton -- SEATED_AT --> The Dreadfort
- House Arryn -- SEATED_AT --> The Eyrie
- House Karstark -- SEATED_AT --> Karhold
- House Umber -- SEATED_AT --> Last Hearth
- House Tarth -- SEATED_AT --> Evenfall Hall

### RULES_FROM (5)

- Joffrey Baratheon -- RULES_FROM --> King's Landing
- Robb Stark -- RULES_FROM --> Winterfell
- Stannis Baratheon -- RULES_FROM --> Dragonstone
- Renly Baratheon -- RULES_FROM --> Storm's End  `{'note': 'crowned at Highgarden with Tyrell support'}`
- Balon Greyjoy -- RULES_FROM --> Pyke

### STAYED_AT (10)

- Tywin Lannister -- STAYED_AT --> Harrenhal  `{'role': 'Army headquarters', 'season': 2}`
- Arya Stark -- STAYED_AT --> Harrenhal  `{'role': "Tywin's cupbearer", 'season': 2}`
- Roose Bolton -- STAYED_AT --> Harrenhal  `{'role': 'Holding the castle', 'season': 3}`
- Jaime Lannister -- STAYED_AT --> Harrenhal  `{'role': 'Prisoner of the Boltons', 'season': 3}`
- Brienne of Tarth -- STAYED_AT --> Harrenhal  `{'role': 'Prisoner of the Boltons', 'season': 3}`
- Stannis Baratheon -- STAYED_AT --> Castle Black  `{'role': 'Camp before marching on Winterfell', 'season': 5}`
- Sansa Stark -- STAYED_AT --> The Eyrie  `{'role': 'Hiding as Alayne', 'season': 4}`
- Petyr Baelish -- STAYED_AT --> The Eyrie  `{'role': 'Lord Protector of the Vale', 'season': 4}`
- Bran Stark -- STAYED_AT --> Winterfell  `{'role': 'Acting Lord of Winterfell', 'season': 2}`
- Rickon Stark -- STAYED_AT --> Winterfell  `{'season': 2}`

### SWORN_TO (6)

- House Bolton -- SWORN_TO --> House Stark
- House Frey -- SWORN_TO --> House Tully
- House Karstark -- SWORN_TO --> House Stark
- House Umber -- SWORN_TO --> House Stark
- House Tully -- SWORN_TO --> House Stark  `{'note': 'the Riverlands joined the Kingdom of the North'}`
- House Tarth -- SWORN_TO --> House Baratheon

### ALLIED_WITH (6)

- House Stark -- ALLIED_WITH --> House Tully  `{'basis': 'marriage of Eddard and Catelyn'}`
- House Frey -- ALLIED_WITH --> House Stark  `{'basis': 'marriage pact for crossing the Twins', 'status': 'broken at the Red Wedding'}`
- House Tyrell -- ALLIED_WITH --> House Baratheon  `{'basis': 'marriage of Renly and Margaery'}`
- House Tyrell -- ALLIED_WITH --> House Lannister  `{'basis': "after Renly's death; Margaery betrothed to Joffrey"}`
- House Frey -- ALLIED_WITH --> House Lannister  `{'basis': 'secret pact for the Red Wedding'}`
- House Bolton -- ALLIED_WITH --> House Lannister  `{'basis': 'secret pact for the Red Wedding'}`

### SERVES (21)

- Tywin Lannister -- SERVES --> Joffrey Baratheon  `{'role': 'Hand of the King'}`
- Tyrion Lannister -- SERVES --> Joffrey Baratheon  `{'role': 'Acting Hand of the King'}`
- Cersei Lannister -- SERVES --> Joffrey Baratheon  `{'role': 'Queen Regent'}`
- Jaime Lannister -- SERVES --> Joffrey Baratheon  `{'role': 'Lord Commander of the Kingsguard'}`
- Davos Seaworth -- SERVES --> Stannis Baratheon  `{'role': 'Advisor and fleet commander'}`
- Roose Bolton -- SERVES --> Robb Stark  `{'role': 'Bannerman'}`
- Walder Frey -- SERVES --> Robb Stark  `{'role': 'Bannerman'}`
- Theon Greyjoy -- SERVES --> Robb Stark  `{'role': 'Ward and advisor'}`
- Catelyn Stark -- SERVES --> Robb Stark  `{'role': 'Advisor and envoy'}`
- Sandor Clegane -- SERVES --> Joffrey Baratheon  `{'role': 'Sworn shield'}`
- Kevan Lannister -- SERVES --> Joffrey Baratheon  `{'role': 'Lannister commander'}`
- Petyr Baelish -- SERVES --> Joffrey Baratheon  `{'role': 'Master of Coin'}`
- Melisandre -- SERVES --> Stannis Baratheon  `{'role': 'Red priestess and advisor'}`
- Brienne of Tarth -- SERVES --> Renly Baratheon  `{'role': 'Rainbow Guard (kingsguard)'}`
- Loras Tyrell -- SERVES --> Renly Baratheon  `{'role': 'Commander and companion'}`
- Rickard Karstark -- SERVES --> Robb Stark  `{'role': 'Bannerman'}`
- Greatjon Umber -- SERVES --> Robb Stark  `{'role': 'Bannerman; first to proclaim Robb King in the North'}`
- Edmure Tully -- SERVES --> Robb Stark  `{'role': 'Bannerman; Lord of Riverrun'}`
- Brynden Tully -- SERVES --> Robb Stark  `{'role': 'Commander'}`
- Yara Greyjoy -- SERVES --> Balon Greyjoy  `{'role': 'Fleet commander'}`
- Theon Greyjoy -- SERVES --> Balon Greyjoy  `{'role': 'Raider of the North (after leaving Robb)'}`

### FOUGHT_IN (21)

- Roose Bolton -- FOUGHT_IN --> Battle of the Green Fork  `{'side': 'Stark', 'role': 'Commander'}`
- Tywin Lannister -- FOUGHT_IN --> Battle of the Green Fork  `{'side': 'Lannister', 'role': 'Commander'}`
- Tyrion Lannister -- FOUGHT_IN --> Battle of the Green Fork  `{'side': 'Lannister', 'role': 'Fighter'}`
- Robb Stark -- FOUGHT_IN --> Battle of the Whispering Wood  `{'side': 'Stark', 'role': 'Commander'}`
- Theon Greyjoy -- FOUGHT_IN --> Battle of the Whispering Wood  `{'side': 'Stark', 'role': 'Fighter'}`
- Jaime Lannister -- FOUGHT_IN --> Battle of the Whispering Wood  `{'side': 'Lannister', 'role': 'Commander (captured)'}`
- Stannis Baratheon -- FOUGHT_IN --> Battle of the Blackwater  `{'side': 'Stannis', 'role': 'Commander'}`
- Davos Seaworth -- FOUGHT_IN --> Battle of the Blackwater  `{'side': 'Stannis', 'role': 'Fleet commander'}`
- Tyrion Lannister -- FOUGHT_IN --> Battle of the Blackwater  `{'side': 'Lannister', 'role': 'Defence commander'}`
- Tywin Lannister -- FOUGHT_IN --> Battle of the Blackwater  `{'side': 'Lannister', 'role': 'Relief force commander'}`
- Joffrey Baratheon -- FOUGHT_IN --> Battle of the Blackwater  `{'side': 'Lannister', 'role': 'King on the walls'}`
- Sandor Clegane -- FOUGHT_IN --> Battle of the Blackwater  `{'side': 'Lannister', 'role': 'Fighter (deserted)'}`
- Loras Tyrell -- FOUGHT_IN --> Battle of the Blackwater  `{'side': 'Lannister', 'role': 'Tyrell relief force'}`
- Theon Greyjoy -- FOUGHT_IN --> Sack of Winterfell  `{'side': 'Greyjoy', 'role': 'Commander of the Ironborn garrison'}`
- Ramsay Bolton -- FOUGHT_IN --> Sack of Winterfell  `{'side': 'Bolton', 'role': 'Commander'}`
- Stannis Baratheon -- FOUGHT_IN --> Battle of Winterfell  `{'side': 'Stannis', 'role': 'Commander'}`
- Ramsay Bolton -- FOUGHT_IN --> Battle of Winterfell  `{'side': 'Bolton', 'role': 'Cavalry commander'}`
- Jaime Lannister -- FOUGHT_IN --> Siege of Riverrun  `{'side': 'Lannister', 'role': 'Commander of the besiegers'}`
- Lothar Frey -- FOUGHT_IN --> Siege of Riverrun  `{'side': 'Lannister', 'role': 'Frey besieger'}`
- Black Walder Rivers -- FOUGHT_IN --> Siege of Riverrun  `{'side': 'Lannister', 'role': 'Frey besieger'}`
- Brynden Tully -- FOUGHT_IN --> Siege of Riverrun  `{'side': 'Tully', 'role': 'Defender of Riverrun'}`

### TOOK_PLACE_AT (13)

- Battle of the Green Fork -- TOOK_PLACE_AT --> Green Fork of the Trident
- Battle of the Whispering Wood -- TOOK_PLACE_AT --> Whispering Wood
- Battle of the Blackwater -- TOOK_PLACE_AT --> King's Landing
- Red Wedding -- TOOK_PLACE_AT --> The Twins
- Assassination of Renly Baratheon -- TOOK_PLACE_AT --> Storm's End  `{'note': "Renly's camp at the siege"}`
- Execution of Eddard Stark -- TOOK_PLACE_AT --> King's Landing
- Death of Robert Baratheon -- TOOK_PLACE_AT --> King's Landing
- Sack of Winterfell -- TOOK_PLACE_AT --> Winterfell
- Battle of Winterfell -- TOOK_PLACE_AT --> Winterfell
- Siege of Riverrun -- TOOK_PLACE_AT --> Riverrun
- Purple Wedding -- TOOK_PLACE_AT --> King's Landing
- Execution of Rickard Karstark -- TOOK_PLACE_AT --> Riverrun
- Death of Balon Greyjoy -- TOOK_PLACE_AT --> Pyke

### PART_OF (13)

- Battle of the Green Fork -- PART_OF --> War of the Five Kings
- Battle of the Whispering Wood -- PART_OF --> War of the Five Kings
- Battle of the Blackwater -- PART_OF --> War of the Five Kings
- Red Wedding -- PART_OF --> War of the Five Kings
- Assassination of Renly Baratheon -- PART_OF --> War of the Five Kings
- Execution of Eddard Stark -- PART_OF --> War of the Five Kings
- Sack of Winterfell -- PART_OF --> War of the Five Kings
- Battle of Winterfell -- PART_OF --> War of the Five Kings
- Siege of Riverrun -- PART_OF --> War of the Five Kings
- Purple Wedding -- PART_OF --> War of the Five Kings
- Execution of Rickard Karstark -- PART_OF --> War of the Five Kings
- Death of Balon Greyjoy -- PART_OF --> War of the Five Kings
- Sacrifice of Shireen Baratheon -- PART_OF --> War of the Five Kings

### TRIGGERED (2)

- Death of Robert Baratheon -- TRIGGERED --> War of the Five Kings
- Execution of Rickard Karstark -- TRIGGERED --> Red Wedding  `{'note': 'the Karstarks left Robb, so he needed the Freys'}`

### KILLED (17)

- Stannis Baratheon -- KILLED --> Renly Baratheon  `{'method': 'Shadow creature conjured by Melisandre', 'year': 299}`
- Roose Bolton -- KILLED --> Robb Stark  `{'method': 'Stabbed at the Red Wedding', 'year': 299}`
- Joffrey Baratheon -- KILLED --> Eddard Stark  `{'method': 'Ordered his execution', 'year': 298}`
- Tyrion Lannister -- KILLED --> Tywin Lannister  `{'method': 'Crossbow', 'year': 300, 'episode': 'S4E10'}`
- Lothar Frey -- KILLED --> Talisa Stark  `{'method': 'Stabbed at the Red Wedding', 'year': 299, 'episode': 'S3E9'}`
- Black Walder Rivers -- KILLED --> Catelyn Stark  `{'method': 'Cut her throat at the Red Wedding', 'year': 299, 'episode': 'S3E9'}`
- Robb Stark -- KILLED --> Rickard Karstark  `{'method': 'Beheaded for murdering prisoners', 'year': 299, 'episode': 'S3E5'}`
- Olenna Tyrell -- KILLED --> Joffrey Baratheon  `{'method': 'Poisoned wine at the Purple Wedding', 'year': 300, 'episode': 'S4E2'}`
- Petyr Baelish -- KILLED --> Lysa Arryn  `{'method': 'Pushed through the Moon Door', 'episode': 'S4E7'}`
- Stannis Baratheon -- KILLED --> Shireen Baratheon  `{'method': 'Burned at the stake as a sacrifice (ordered)', 'episode': 'S5E9'}`
- Brienne of Tarth -- KILLED --> Stannis Baratheon  `{'method': 'Executed after the Battle of Winterfell (off-screen)', 'episode': 'S5E10'}`
- Ramsay Bolton -- KILLED --> Roose Bolton  `{'method': 'Stabbed', 'episode': 'S6E2'}`
- Euron Greyjoy -- KILLED --> Balon Greyjoy  `{'method': 'Thrown from a rope bridge', 'episode': 'S6E2'}`
- Ramsay Bolton -- KILLED --> Rickon Stark  `{'method': 'Arrow', 'episode': 'S6E9'}`
- Arya Stark -- KILLED --> Walder Frey  `{'method': 'Cut his throat', 'episode': 'S6E10'}`
- Arya Stark -- KILLED --> Lothar Frey  `{'method': 'Killed and baked into a pie', 'episode': 'S6E10'}`
- Arya Stark -- KILLED --> Black Walder Rivers  `{'method': 'Killed and baked into a pie', 'episode': 'S6E10'}`

### ORCHESTRATED (12)

- Walder Frey -- ORCHESTRATED --> Red Wedding
- Roose Bolton -- ORCHESTRATED --> Red Wedding
- Tywin Lannister -- ORCHESTRATED --> Red Wedding
- Stannis Baratheon -- ORCHESTRATED --> Assassination of Renly Baratheon
- Joffrey Baratheon -- ORCHESTRATED --> Execution of Eddard Stark
- Olenna Tyrell -- ORCHESTRATED --> Purple Wedding
- Petyr Baelish -- ORCHESTRATED --> Purple Wedding
- Robb Stark -- ORCHESTRATED --> Execution of Rickard Karstark
- Euron Greyjoy -- ORCHESTRATED --> Death of Balon Greyjoy
- Stannis Baratheon -- ORCHESTRATED --> Sacrifice of Shireen Baratheon
- Melisandre -- ORCHESTRATED --> Sacrifice of Shireen Baratheon
- Melisandre -- ORCHESTRATED --> Assassination of Renly Baratheon  `{'note': 'gave birth to the shadow'}`

### VICTIM_OF (10)

- Robb Stark -- VICTIM_OF --> Red Wedding
- Catelyn Stark -- VICTIM_OF --> Red Wedding
- Renly Baratheon -- VICTIM_OF --> Assassination of Renly Baratheon
- Eddard Stark -- VICTIM_OF --> Execution of Eddard Stark
- Robert Baratheon -- VICTIM_OF --> Death of Robert Baratheon
- Talisa Stark -- VICTIM_OF --> Red Wedding
- Joffrey Baratheon -- VICTIM_OF --> Purple Wedding
- Rickard Karstark -- VICTIM_OF --> Execution of Rickard Karstark
- Balon Greyjoy -- VICTIM_OF --> Death of Balon Greyjoy
- Shireen Baratheon -- VICTIM_OF --> Sacrifice of Shireen Baratheon

### CAPTURED (3)

- Robb Stark -- CAPTURED --> Jaime Lannister  `{'event': 'Battle of the Whispering Wood', 'year': 298}`
- Ramsay Bolton -- CAPTURED --> Theon Greyjoy  `{'event': 'Sack of Winterfell', 'year': 299}`
- Walder Frey -- CAPTURED --> Edmure Tully  `{'event': 'Red Wedding', 'year': 299}`

### SEIZED (3)

- Theon Greyjoy -- SEIZED --> Winterfell  `{'year': 299, 'episode': 'S2E6'}`
- Roose Bolton -- SEIZED --> Winterfell  `{'note': 'named Warden of the North by Tywin', 'season': 5}`
- Jaime Lannister -- SEIZED --> Riverrun  `{'episode': 'S6E8'}`


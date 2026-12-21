// Full build script for the War of the Five Kings knowledge graph (INF 528 final project)
// Run on an EMPTY database. Order: Part 1, then load the ontology
//   (python ontology/build_ontology.py && python ontology/load_ontology_rdflib_neo4j.py),
// then Parts 2, 3 and 4. tools/build_kg.py does all of this automatically.
// The Wikidata layer is added afterwards by wikidata/wikidata_enrichment.py;
// cypher/full_export_apoc.cypher (written by the notebook) contains the complete final graph.

// ===================== Part 1: LPG (CREATE statements) =====================
// =====================================================================
// INF 528 – Final Project  |  Topic 6: Game of Thrones – The War of the Five Kings
// Step 1: Labeled Property Graph (LPG) – hand-written CREATE statements
// Scaled up from Assignment #4 (46 nodes / 104 relationships) to the whole war.
// Source text: "War of the Five Kings" and the linked battle / character articles
//              (A Wiki of Ice and Fire / Game of Thrones Wiki).
// Canon: HBO TV series, seasons 1–6 (the war runs from Robert's death, S1E7,
//        to the fall of Riverrun, S6E8). Years are in AC where the show gives them;
//        later events carry only their episode.
// `status` = status at the end of the series.
// Lines marked  // A4  existed in Assignment #4; everything else is new.
// Run once on an EMPTY database:   MATCH (n) DETACH DELETE n;
// NOTE: no classes / ontology here – this is ONLY the LPG.
// =====================================================================

CREATE
// ============================ HOUSES (12) =============================
  (stark:House     {name:'House Stark',     words:'Winter Is Coming',     sigil:'Direwolf',     region:'The North'}),        // A4
  (lannister:House {name:'House Lannister', words:'Hear Me Roar!',        sigil:'Lion',         region:'The Westerlands'}),  // A4
  (baratheon:House {name:'House Baratheon', words:'Ours Is the Fury',     sigil:'Crowned stag', region:'The Stormlands'}),   // A4
  (greyjoy:House   {name:'House Greyjoy',   words:'We Do Not Sow',        sigil:'Kraken',       region:'The Iron Islands'}), // A4
  (tyrell:House    {name:'House Tyrell',    words:'Growing Strong',       sigil:'Rose',         region:'The Reach'}),        // A4
  (tully:House     {name:'House Tully',     words:'Family, Duty, Honor',  sigil:'Trout',        region:'The Riverlands'}),   // A4
  (frey:House      {name:'House Frey',                                    sigil:'Two towers',   region:'The Riverlands'}),   // A4
  (bolton:House    {name:'House Bolton',    words:'Our Blades Are Sharp', sigil:'Flayed man',   region:'The North'}),        // A4
  (arryn:House     {name:'House Arryn',     words:'As High as Honor',     sigil:'Falcon and moon', region:'The Vale'}),
  (karstark:House  {name:'House Karstark',  words:'The Sun of Winter',    sigil:'White sunburst', region:'The North'}),
  (umber:House     {name:'House Umber',                                   sigil:'Roaring giant', region:'The North'}),
  (tarth:House     {name:'House Tarth',                                   sigil:'Suns and moons', region:'The Stormlands'}),

// ============================ LOCATIONS (18) ==========================
// castles carry the extra label :Castle
  (winterfell:Location:Castle     {name:'Winterfell',                type:'Castle',        region:'The North'}),       // A4
  (casterlyRock:Location:Castle   {name:'Casterly Rock',             type:'Castle',        region:'The Westerlands'}), // A4
  (kingsLanding:Location          {name:"King's Landing",            type:'City',          region:'The Crownlands'}),  // A4
  (dragonstone:Location:Castle    {name:'Dragonstone',               type:'Island castle', region:'The Crownlands'}),  // A4
  (stormsEnd:Location:Castle      {name:"Storm's End",               type:'Castle',        region:'The Stormlands'}),  // A4
  (pyke:Location:Castle           {name:'Pyke',                      type:'Island castle', region:'The Iron Islands'}),// A4
  (highgarden:Location:Castle     {name:'Highgarden',                type:'Castle',        region:'The Reach'}),       // A4
  (riverrun:Location:Castle       {name:'Riverrun',                  type:'Castle',        region:'The Riverlands'}),  // A4
  (theTwins:Location:Castle       {name:'The Twins',                 type:'Castle',        region:'The Riverlands'}),  // A4
  (dreadfort:Location:Castle      {name:'The Dreadfort',             type:'Castle',        region:'The North'}),       // A4
  (greenFork:Location             {name:'Green Fork of the Trident', type:'River',         region:'The Riverlands'}),  // A4
  (whisperingWood:Location        {name:'Whispering Wood',           type:'Forest',        region:'The Riverlands'}),  // A4
  (harrenhal:Location:Castle      {name:'Harrenhal',                 type:'Castle',        region:'The Riverlands'}),
  (eyrie:Location:Castle          {name:'The Eyrie',                 type:'Castle',        region:'The Vale'}),
  (karhold:Location:Castle        {name:'Karhold',                   type:'Castle',        region:'The North'}),
  (lastHearth:Location:Castle     {name:'Last Hearth',               type:'Castle',        region:'The North'}),
  (evenfall:Location:Castle       {name:'Evenfall Hall',             type:'Castle',        region:'The Stormlands'}),
  (castleBlack:Location:Castle    {name:'Castle Black',              type:'Castle',        region:'The Wall'}),

// ============================ THE FIVE KINGS (5) ======================
  (joffrey:Character:King {name:'Joffrey Baratheon', title:'King of the Andals and the First Men',
                           claim:'Iron Throne, as eldest son of Robert', status:'Deceased'}),                       // A4
  (robb:Character:King    {name:'Robb Stark', title:'King in the North', alias:'The Young Wolf',
                           claim:'Independence of the North and the Riverlands', status:'Deceased'}),               // A4
  (stannis:Character:King {name:'Stannis Baratheon', title:'King of the Andals and the First Men (claimant)',
                           claim:"Iron Throne, as Robert's elder brother", status:'Deceased'}),                     // A4
  (renly:Character:King   {name:'Renly Baratheon', title:'King of the Andals and the First Men (claimant)',
                           claim:"Iron Throne, as Robert's popular younger brother", status:'Deceased'}),           // A4
  (balon:Character:King   {name:'Balon Greyjoy', title:'King of the Iron Islands',
                           claim:'Independence of the Iron Islands', status:'Deceased'}),                           // A4

// ============================ OTHER CHARACTERS (42) ===================
  (robert:Character   {name:'Robert Baratheon',  title:'King of the Andals and the First Men (died before the war)', status:'Deceased'}), // A4
  (steffon:Character  {name:'Steffon Baratheon', title:"Lord of Storm's End", status:'Deceased'}),                  // A4
  (tywin:Character    {name:'Tywin Lannister',   title:'Lord of Casterly Rock; Hand of the King', status:'Deceased'}), // A4
  (jaime:Character    {name:'Jaime Lannister',   title:'Lord Commander of the Kingsguard', alias:'Kingslayer', status:'Deceased'}), // A4
  (cersei:Character   {name:'Cersei Lannister',  title:'Queen Regent', status:'Deceased'}),                          // A4
  (tyrion:Character   {name:'Tyrion Lannister',  title:'Acting Hand of the King', alias:'The Imp', status:'Alive'}),  // A4
  (eddard:Character   {name:'Eddard Stark',      title:'Lord of Winterfell; Hand of the King', alias:'Ned', status:'Deceased'}), // A4
  (catelyn:Character  {name:'Catelyn Stark',     title:'Lady of Winterfell', status:'Deceased'}),                    // A4
  (walder:Character   {name:'Walder Frey',       title:'Lord of the Crossing', status:'Deceased'}),                  // A4
  (roose:Character    {name:'Roose Bolton',      title:'Lord of the Dreadfort; Warden of the North', status:'Deceased'}), // A4
  (theon:Character    {name:'Theon Greyjoy',     title:'Prince of the Iron Islands', alias:'Reek', status:'Deceased'}), // A4
  (davos:Character    {name:'Davos Seaworth',    title:'The Onion Knight', status:'Alive'}),                         // A4
  (margaery:Character {name:'Margaery Tyrell',   title:'Queen', status:'Deceased'}),                                 // A4
  // House Stark
  (talisa:Character   {name:'Talisa Stark',      title:'Queen in the North', alias:'Talisa Maegyr', status:'Deceased'}),
  (sansa:Character    {name:'Sansa Stark',       title:'Lady of Winterfell', status:'Alive'}),
  (arya:Character     {name:'Arya Stark',        title:'Princess of the North', status:'Alive'}),
  (bran:Character     {name:'Bran Stark',        title:'Acting Lord of Winterfell', status:'Alive'}),
  (rickon:Character   {name:'Rickon Stark',      title:'Prince of the North', status:'Deceased'}),
  // House Tully / House Arryn
  (hoster:Character   {name:'Hoster Tully',      title:'Lord of Riverrun', status:'Deceased'}),
  (edmure:Character   {name:'Edmure Tully',      title:'Lord of Riverrun', status:'Alive'}),
  (brynden:Character  {name:'Brynden Tully',     title:'Knight of Riverrun', alias:'The Blackfish', status:'Deceased'}),
  (lysa:Character     {name:'Lysa Arryn',        title:'Lady of the Eyrie', status:'Deceased'}),
  (robin:Character    {name:'Robin Arryn',       title:'Lord of the Eyrie', status:'Alive'}),
  // House Lannister / court of King's Landing
  (tommen:Character   {name:'Tommen Baratheon',  title:'King of the Andals and the First Men (succeeded Joffrey)', status:'Deceased'}),
  (myrcella:Character {name:'Myrcella Baratheon', title:'Princess', status:'Deceased'}),
  (kevan:Character    {name:'Kevan Lannister',   title:'Lannister commander; later Hand of the King', status:'Deceased'}),
  (sandor:Character   {name:'Sandor Clegane',    title:'Sworn shield of Joffrey', alias:'The Hound', status:'Deceased'}),
  (petyr:Character    {name:'Petyr Baelish',     title:'Master of Coin; Lord Protector of the Vale', alias:'Littlefinger', status:'Deceased'}),
  // Stannis's camp
  (selyse:Character   {name:'Selyse Baratheon',  title:'Queen (wife of Stannis)', status:'Deceased'}),
  (shireen:Character  {name:'Shireen Baratheon', title:'Princess', status:'Deceased'}),
  (melisandre:Character {name:'Melisandre',      title:'Red Priestess of R\'hllor', alias:'The Red Woman', status:'Deceased'}),
  (brienne:Character  {name:'Brienne of Tarth',  title:'Knight; member of the Rainbow Guard', status:'Alive'}),
  // House Tyrell
  (olenna:Character   {name:'Olenna Tyrell',     title:'Lady of Highgarden', alias:'Queen of Thorns', status:'Deceased'}),
  (mace:Character     {name:'Mace Tyrell',       title:'Lord of Highgarden; Master of Coin', status:'Deceased'}),
  (loras:Character    {name:'Loras Tyrell',      title:'Knight of Flowers', status:'Deceased'}),
  // House Greyjoy
  (yara:Character     {name:'Yara Greyjoy',      title:'Princess of the Iron Islands', status:'Alive'}),
  (euron:Character    {name:'Euron Greyjoy',     title:'King of the Iron Islands (after Balon)', status:'Deceased'}),
  // House Bolton / House Frey / Northern bannermen
  (ramsay:Character   {name:'Ramsay Bolton',     title:'Lord of Winterfell', alias:'Ramsay Snow', status:'Deceased'}),
  (lothar:Character   {name:'Lothar Frey',       title:'Son of Walder Frey', status:'Deceased'}),
  (blackWalder:Character {name:'Black Walder Rivers', title:'Bastard son of Walder Frey', status:'Deceased'}),
  (rickard:Character  {name:'Rickard Karstark',  title:'Lord of Karhold', status:'Deceased'}),
  (greatjon:Character {name:'Greatjon Umber',    title:'Lord of the Last Hearth', status:'Unknown'}),

// ============================ EVENTS (15) =============================
  (war:Event           {name:'War of the Five Kings', type:'War', startYear:298, endYear:302}),                       // A4
  (robertDeath:Event   {name:'Death of Robert Baratheon', type:'Death', year:298, episode:'S1E7'}),                  // A4
  (nedExecution:Event  {name:'Execution of Eddard Stark', type:'Execution', year:298, episode:'S1E9'}),              // A4
  (renlyDeath:Event    {name:'Assassination of Renly Baratheon', type:'Assassination', year:299, episode:'S2E5'}),  // A4
  (redWedding:Event:Wedding {name:'Red Wedding', type:'Massacre', year:299, episode:'S3E9',
                             note:'Wedding of Edmure Tully and Roslin Frey'}),                                         // A4 (+ :Wedding)
  (bGreenFork:Event:Battle      {name:'Battle of the Green Fork', year:298, episode:'S1E9', outcome:'Lannister victory'}),            // A4
  (bWhisperingWood:Event:Battle {name:'Battle of the Whispering Wood', year:298, episode:'S1E9', outcome:'Stark victory; Jaime Lannister captured'}), // A4
  (bBlackwater:Event:Battle     {name:'Battle of the Blackwater', year:299, episode:'S2E9', outcome:'Lannister-Tyrell victory'}),     // A4
  (sackWinterfell:Event:Battle  {name:'Sack of Winterfell', year:299, episode:'S2E10', outcome:'Bolton victory; Winterfell burned, Theon Greyjoy captured'}),
  (bWinterfell:Event:Battle     {name:'Battle of Winterfell', episode:'S5E10', outcome:'Bolton victory; Stannis Baratheon defeated and killed'}),
  (siegeRiverrun:Event:Battle:Siege {name:'Siege of Riverrun', episode:'S6E7-S6E8', outcome:'Lannister-Frey victory; Edmure Tully surrendered Riverrun'}),
  (purpleWedding:Event:Wedding  {name:'Purple Wedding', type:'Assassination', year:300, episode:'S4E2',
                                 note:'Wedding of Joffrey Baratheon and Margaery Tyrell'}),
  (karstarkExecution:Event      {name:'Execution of Rickard Karstark', type:'Execution', year:299, episode:'S3E5'}),
  (balonDeath:Event             {name:'Death of Balon Greyjoy', type:'Assassination', episode:'S6E2'}),
  (shireenSacrifice:Event       {name:'Sacrifice of Shireen Baratheon', type:'Sacrifice', episode:'S5E9'}),

// =====================================================================
// RELATIONSHIPS
// =====================================================================

// ---- MEMBER_OF (Character -> House) ----
  (joffrey)-[:MEMBER_OF]->(baratheon),          // A4
  (robb)-[:MEMBER_OF]->(stark),                 // A4
  (stannis)-[:MEMBER_OF]->(baratheon),          // A4
  (renly)-[:MEMBER_OF]->(baratheon),            // A4
  (balon)-[:MEMBER_OF]->(greyjoy),              // A4
  (robert)-[:MEMBER_OF]->(baratheon),           // A4
  (steffon)-[:MEMBER_OF]->(baratheon),          // A4
  (tywin)-[:MEMBER_OF]->(lannister),            // A4
  (jaime)-[:MEMBER_OF]->(lannister),            // A4
  (cersei)-[:MEMBER_OF]->(lannister),           // A4
  (tyrion)-[:MEMBER_OF]->(lannister),           // A4
  (eddard)-[:MEMBER_OF]->(stark),               // A4
  (catelyn)-[:MEMBER_OF {by:'marriage'}]->(stark),  // A4
  (catelyn)-[:MEMBER_OF {by:'birth'}]->(tully),     // A4
  (walder)-[:MEMBER_OF]->(frey),                // A4
  (roose)-[:MEMBER_OF]->(bolton),               // A4
  (theon)-[:MEMBER_OF]->(greyjoy),              // A4
  (margaery)-[:MEMBER_OF]->(tyrell),            // A4
  (talisa)-[:MEMBER_OF {by:'marriage'}]->(stark),
  (sansa)-[:MEMBER_OF]->(stark),
  (arya)-[:MEMBER_OF]->(stark),
  (bran)-[:MEMBER_OF]->(stark),
  (rickon)-[:MEMBER_OF]->(stark),
  (hoster)-[:MEMBER_OF]->(tully),
  (edmure)-[:MEMBER_OF]->(tully),
  (brynden)-[:MEMBER_OF]->(tully),
  (lysa)-[:MEMBER_OF {by:'birth'}]->(tully),
  (lysa)-[:MEMBER_OF {by:'marriage'}]->(arryn),
  (robin)-[:MEMBER_OF]->(arryn),
  (tommen)-[:MEMBER_OF]->(baratheon),
  (myrcella)-[:MEMBER_OF]->(baratheon),
  (kevan)-[:MEMBER_OF]->(lannister),
  (selyse)-[:MEMBER_OF {by:'marriage'}]->(baratheon),
  (shireen)-[:MEMBER_OF]->(baratheon),
  (brienne)-[:MEMBER_OF]->(tarth),
  (olenna)-[:MEMBER_OF {by:'marriage'}]->(tyrell),
  (mace)-[:MEMBER_OF]->(tyrell),
  (loras)-[:MEMBER_OF]->(tyrell),
  (yara)-[:MEMBER_OF]->(greyjoy),
  (euron)-[:MEMBER_OF]->(greyjoy),
  (ramsay)-[:MEMBER_OF {note:'legitimized by King Tommen'}]->(bolton),
  (lothar)-[:MEMBER_OF]->(frey),
  (blackWalder)-[:MEMBER_OF {note:'bastard son'}]->(frey),
  (rickard)-[:MEMBER_OF]->(karstark),
  (greatjon)-[:MEMBER_OF]->(umber),

// ---- HEAD_OF (Character -> House): lord / head of the house at some point of the story ----
  (steffon)-[:HEAD_OF {until:'before the war'}]->(baratheon),
  (robert)-[:HEAD_OF {until:298}]->(baratheon),
  (eddard)-[:HEAD_OF {until:298}]->(stark),
  (robb)-[:HEAD_OF {since:298, until:299}]->(stark),
  (tywin)-[:HEAD_OF {until:300}]->(lannister),
  (balon)-[:HEAD_OF {until:'S6E2'}]->(greyjoy),
  (euron)-[:HEAD_OF {since:'S6E5', note:'elected at the Kingsmoot'}]->(greyjoy),
  (mace)-[:HEAD_OF]->(tyrell),
  (hoster)-[:HEAD_OF {until:299}]->(tully),
  (edmure)-[:HEAD_OF {since:299}]->(tully),
  (walder)-[:HEAD_OF]->(frey),
  (roose)-[:HEAD_OF {until:'S6E2'}]->(bolton),
  (ramsay)-[:HEAD_OF {since:'S6E2'}]->(bolton),
  (robin)-[:HEAD_OF {note:'Lysa Arryn ruled as regent'}]->(arryn),
  (rickard)-[:HEAD_OF {until:299}]->(karstark),
  (greatjon)-[:HEAD_OF]->(umber),

// ---- SUCCEEDED (successor -> predecessor) ----
  (joffrey)-[:SUCCEEDED {title:'King on the Iron Throne'}]->(robert),
  (tommen)-[:SUCCEEDED {title:'King on the Iron Throne'}]->(joffrey),
  (robb)-[:SUCCEEDED {title:'Lord of Winterfell'}]->(eddard),
  (edmure)-[:SUCCEEDED {title:'Lord of Riverrun'}]->(hoster),
  (ramsay)-[:SUCCEEDED {title:'Lord of the Dreadfort'}]->(roose),
  (euron)-[:SUCCEEDED {title:'King of the Iron Islands'}]->(balon),

// ---- PARENT_OF (Character -> Character) ----
  (steffon)-[:PARENT_OF]->(robert),             // A4
  (steffon)-[:PARENT_OF]->(stannis),            // A4
  (steffon)-[:PARENT_OF]->(renly),              // A4
  (tywin)-[:PARENT_OF]->(jaime),                // A4
  (tywin)-[:PARENT_OF]->(cersei),               // A4
  (tywin)-[:PARENT_OF]->(tyrion),               // A4
  (cersei)-[:PARENT_OF]->(joffrey),             // A4
  (robert)-[:PARENT_OF {note:'legal (presumed) father'}]->(joffrey),  // A4
  (eddard)-[:PARENT_OF]->(robb),                // A4
  (catelyn)-[:PARENT_OF]->(robb),               // A4
  (balon)-[:PARENT_OF]->(theon),                // A4
  (jaime)-[:PARENT_OF {note:'biological father'}]->(joffrey),
  (cersei)-[:PARENT_OF]->(tommen),
  (cersei)-[:PARENT_OF]->(myrcella),
  (jaime)-[:PARENT_OF {note:'biological father'}]->(tommen),
  (jaime)-[:PARENT_OF {note:'biological father'}]->(myrcella),
  (robert)-[:PARENT_OF {note:'legal (presumed) father'}]->(tommen),
  (robert)-[:PARENT_OF {note:'legal (presumed) father'}]->(myrcella),
  (eddard)-[:PARENT_OF]->(sansa),
  (eddard)-[:PARENT_OF]->(arya),
  (eddard)-[:PARENT_OF]->(bran),
  (eddard)-[:PARENT_OF]->(rickon),
  (catelyn)-[:PARENT_OF]->(sansa),
  (catelyn)-[:PARENT_OF]->(arya),
  (catelyn)-[:PARENT_OF]->(bran),
  (catelyn)-[:PARENT_OF]->(rickon),
  (hoster)-[:PARENT_OF]->(catelyn),
  (hoster)-[:PARENT_OF]->(edmure),
  (hoster)-[:PARENT_OF]->(lysa),
  (lysa)-[:PARENT_OF]->(robin),
  (stannis)-[:PARENT_OF]->(shireen),
  (selyse)-[:PARENT_OF]->(shireen),
  (olenna)-[:PARENT_OF]->(mace),
  (mace)-[:PARENT_OF]->(margaery),
  (mace)-[:PARENT_OF]->(loras),
  (balon)-[:PARENT_OF]->(yara),
  (roose)-[:PARENT_OF]->(ramsay),
  (walder)-[:PARENT_OF]->(lothar),
  (walder)-[:PARENT_OF]->(blackWalder),

// ---- SIBLING_OF stated directly in the text (parents not in the graph) ----
  (tywin)-[:SIBLING_OF]->(kevan),
  (hoster)-[:SIBLING_OF]->(brynden),
  (balon)-[:SIBLING_OF]->(euron),

// ---- MARRIED_TO (Character -> Character) ----
  (robert)-[:MARRIED_TO]->(cersei),             // A4
  (eddard)-[:MARRIED_TO]->(catelyn),            // A4
  (renly)-[:MARRIED_TO {year:299}]->(margaery), // A4
  (joffrey)-[:MARRIED_TO {year:300, episode:'S4E2'}]->(margaery),  // A4
  (robb)-[:MARRIED_TO {episode:'S2E10'}]->(talisa),
  (tyrion)-[:MARRIED_TO {episode:'S3E8'}]->(sansa),
  (ramsay)-[:MARRIED_TO {episode:'S5E6'}]->(sansa),
  (stannis)-[:MARRIED_TO]->(selyse),
  (petyr)-[:MARRIED_TO {episode:'S4E5'}]->(lysa),
  (tommen)-[:MARRIED_TO {episode:'S5E3'}]->(margaery),

// ---- SEATED_AT (House -> Location) ----
  (stark)-[:SEATED_AT]->(winterfell),           // A4
  (lannister)-[:SEATED_AT]->(casterlyRock),     // A4
  (baratheon)-[:SEATED_AT]->(stormsEnd),        // A4
  (greyjoy)-[:SEATED_AT]->(pyke),               // A4
  (tyrell)-[:SEATED_AT]->(highgarden),          // A4
  (tully)-[:SEATED_AT]->(riverrun),             // A4
  (frey)-[:SEATED_AT]->(theTwins),              // A4
  (bolton)-[:SEATED_AT]->(dreadfort),           // A4
  (arryn)-[:SEATED_AT]->(eyrie),
  (karstark)-[:SEATED_AT]->(karhold),
  (umber)-[:SEATED_AT]->(lastHearth),
  (tarth)-[:SEATED_AT]->(evenfall),

// ---- RULES_FROM (King -> Location) ----
  (joffrey)-[:RULES_FROM]->(kingsLanding),      // A4
  (robb)-[:RULES_FROM]->(winterfell),           // A4
  (stannis)-[:RULES_FROM]->(dragonstone),       // A4
  (renly)-[:RULES_FROM {note:'crowned at Highgarden with Tyrell support'}]->(stormsEnd),  // A4
  (balon)-[:RULES_FROM]->(pyke),                // A4

// ---- STAYED_AT (Character -> Location): where a character lived / was held during the war ----
  (tywin)-[:STAYED_AT {role:'Army headquarters', season:2}]->(harrenhal),
  (arya)-[:STAYED_AT {role:"Tywin's cupbearer", season:2}]->(harrenhal),
  (roose)-[:STAYED_AT {role:'Holding the castle', season:3}]->(harrenhal),
  (jaime)-[:STAYED_AT {role:'Prisoner of the Boltons', season:3}]->(harrenhal),
  (brienne)-[:STAYED_AT {role:'Prisoner of the Boltons', season:3}]->(harrenhal),
  (stannis)-[:STAYED_AT {role:'Camp before marching on Winterfell', season:5}]->(castleBlack),
  (sansa)-[:STAYED_AT {role:'Hiding as Alayne', season:4}]->(eyrie),
  (petyr)-[:STAYED_AT {role:'Lord Protector of the Vale', season:4}]->(eyrie),
  (bran)-[:STAYED_AT {role:'Acting Lord of Winterfell', season:2}]->(winterfell),
  (rickon)-[:STAYED_AT {season:2}]->(winterfell),

// ---- SWORN_TO (House -> House, vassal -> liege) ----
  (bolton)-[:SWORN_TO]->(stark),                // A4
  (frey)-[:SWORN_TO]->(tully),                  // A4
  (karstark)-[:SWORN_TO]->(stark),
  (umber)-[:SWORN_TO]->(stark),
  (tully)-[:SWORN_TO {note:'the Riverlands joined the Kingdom of the North'}]->(stark),
  (tarth)-[:SWORN_TO]->(baratheon),

// ---- ALLIED_WITH (House -> House) — stored in ONE direction only ----
  (stark)-[:ALLIED_WITH {basis:'marriage of Eddard and Catelyn'}]->(tully),                                    // A4
  (frey)-[:ALLIED_WITH {basis:'marriage pact for crossing the Twins', status:'broken at the Red Wedding'}]->(stark), // A4
  (tyrell)-[:ALLIED_WITH {basis:'marriage of Renly and Margaery'}]->(baratheon),                                // A4
  (tyrell)-[:ALLIED_WITH {basis:"after Renly's death; Margaery betrothed to Joffrey"}]->(lannister),           // A4
  (frey)-[:ALLIED_WITH {basis:'secret pact for the Red Wedding'}]->(lannister),                                 // A4
  (bolton)-[:ALLIED_WITH {basis:'secret pact for the Red Wedding'}]->(lannister),                               // A4

// ---- SERVES (Character -> King) ----
  (tywin)-[:SERVES {role:'Hand of the King'}]->(joffrey),                    // A4
  (tyrion)-[:SERVES {role:'Acting Hand of the King'}]->(joffrey),            // A4
  (cersei)-[:SERVES {role:'Queen Regent'}]->(joffrey),                       // A4
  (jaime)-[:SERVES {role:'Lord Commander of the Kingsguard'}]->(joffrey),    // A4
  (davos)-[:SERVES {role:'Advisor and fleet commander'}]->(stannis),         // A4
  (roose)-[:SERVES {role:'Bannerman'}]->(robb),                              // A4
  (walder)-[:SERVES {role:'Bannerman'}]->(robb),                             // A4
  (theon)-[:SERVES {role:'Ward and advisor'}]->(robb),                       // A4
  (catelyn)-[:SERVES {role:'Advisor and envoy'}]->(robb),                    // A4
  (sandor)-[:SERVES {role:'Sworn shield'}]->(joffrey),
  (kevan)-[:SERVES {role:'Lannister commander'}]->(joffrey),
  (petyr)-[:SERVES {role:'Master of Coin'}]->(joffrey),
  (melisandre)-[:SERVES {role:'Red priestess and advisor'}]->(stannis),
  (brienne)-[:SERVES {role:'Rainbow Guard (kingsguard)'}]->(renly),
  (loras)-[:SERVES {role:'Commander and companion'}]->(renly),
  (rickard)-[:SERVES {role:'Bannerman'}]->(robb),
  (greatjon)-[:SERVES {role:'Bannerman; first to proclaim Robb King in the North'}]->(robb),
  (edmure)-[:SERVES {role:'Bannerman; Lord of Riverrun'}]->(robb),
  (brynden)-[:SERVES {role:'Commander'}]->(robb),
  (yara)-[:SERVES {role:'Fleet commander'}]->(balon),
  (theon)-[:SERVES {role:'Raider of the North (after leaving Robb)'}]->(balon),

// ---- FOUGHT_IN (Character -> Battle), side = which camp ----
  (roose)-[:FOUGHT_IN  {side:'Stark',     role:'Commander'}]->(bGreenFork),              // A4
  (tywin)-[:FOUGHT_IN  {side:'Lannister', role:'Commander'}]->(bGreenFork),              // A4
  (tyrion)-[:FOUGHT_IN {side:'Lannister', role:'Fighter'}]->(bGreenFork),                // A4
  (robb)-[:FOUGHT_IN   {side:'Stark',     role:'Commander'}]->(bWhisperingWood),         // A4
  (theon)-[:FOUGHT_IN  {side:'Stark',     role:'Fighter'}]->(bWhisperingWood),           // A4
  (jaime)-[:FOUGHT_IN  {side:'Lannister', role:'Commander (captured)'}]->(bWhisperingWood), // A4
  (stannis)-[:FOUGHT_IN {side:'Stannis',  role:'Commander'}]->(bBlackwater),             // A4
  (davos)-[:FOUGHT_IN  {side:'Stannis',   role:'Fleet commander'}]->(bBlackwater),       // A4
  (tyrion)-[:FOUGHT_IN {side:'Lannister', role:'Defence commander'}]->(bBlackwater),     // A4
  (tywin)-[:FOUGHT_IN  {side:'Lannister', role:'Relief force commander'}]->(bBlackwater),// A4
  (joffrey)-[:FOUGHT_IN {side:'Lannister', role:'King on the walls'}]->(bBlackwater),    // A4
  (sandor)-[:FOUGHT_IN {side:'Lannister', role:'Fighter (deserted)'}]->(bBlackwater),
  (loras)-[:FOUGHT_IN  {side:'Lannister', role:'Tyrell relief force'}]->(bBlackwater),
  (theon)-[:FOUGHT_IN  {side:'Greyjoy',   role:'Commander of the Ironborn garrison'}]->(sackWinterfell),
  (ramsay)-[:FOUGHT_IN {side:'Bolton',    role:'Commander'}]->(sackWinterfell),
  (stannis)-[:FOUGHT_IN {side:'Stannis',  role:'Commander'}]->(bWinterfell),
  (ramsay)-[:FOUGHT_IN {side:'Bolton',    role:'Cavalry commander'}]->(bWinterfell),
  (jaime)-[:FOUGHT_IN  {side:'Lannister', role:'Commander of the besiegers'}]->(siegeRiverrun),
  (lothar)-[:FOUGHT_IN {side:'Lannister', role:'Frey besieger'}]->(siegeRiverrun),
  (blackWalder)-[:FOUGHT_IN {side:'Lannister', role:'Frey besieger'}]->(siegeRiverrun),
  (brynden)-[:FOUGHT_IN {side:'Tully',    role:'Defender of Riverrun'}]->(siegeRiverrun),

// ---- TOOK_PLACE_AT (Event -> Location) ----
  (bGreenFork)-[:TOOK_PLACE_AT]->(greenFork),           // A4
  (bWhisperingWood)-[:TOOK_PLACE_AT]->(whisperingWood), // A4
  (bBlackwater)-[:TOOK_PLACE_AT]->(kingsLanding),       // A4
  (redWedding)-[:TOOK_PLACE_AT]->(theTwins),            // A4
  (renlyDeath)-[:TOOK_PLACE_AT {note:"Renly's camp at the siege"}]->(stormsEnd), // A4
  (nedExecution)-[:TOOK_PLACE_AT]->(kingsLanding),      // A4
  (robertDeath)-[:TOOK_PLACE_AT]->(kingsLanding),       // A4
  (sackWinterfell)-[:TOOK_PLACE_AT]->(winterfell),
  (bWinterfell)-[:TOOK_PLACE_AT]->(winterfell),
  (siegeRiverrun)-[:TOOK_PLACE_AT]->(riverrun),
  (purpleWedding)-[:TOOK_PLACE_AT]->(kingsLanding),
  (karstarkExecution)-[:TOOK_PLACE_AT]->(riverrun),
  (balonDeath)-[:TOOK_PLACE_AT]->(pyke),

// ---- PART_OF / TRIGGERED (Event -> Event) ----
  (bGreenFork)-[:PART_OF]->(war),               // A4
  (bWhisperingWood)-[:PART_OF]->(war),          // A4
  (bBlackwater)-[:PART_OF]->(war),              // A4
  (redWedding)-[:PART_OF]->(war),               // A4
  (renlyDeath)-[:PART_OF]->(war),               // A4
  (nedExecution)-[:PART_OF]->(war),             // A4
  (robertDeath)-[:TRIGGERED]->(war),            // A4
  (sackWinterfell)-[:PART_OF]->(war),
  (bWinterfell)-[:PART_OF]->(war),
  (siegeRiverrun)-[:PART_OF]->(war),
  (purpleWedding)-[:PART_OF]->(war),
  (karstarkExecution)-[:PART_OF]->(war),
  (balonDeath)-[:PART_OF]->(war),
  (shireenSacrifice)-[:PART_OF]->(war),
  (karstarkExecution)-[:TRIGGERED {note:'the Karstarks left Robb, so he needed the Freys'}]->(redWedding),

// ---- KILLED (Character -> Character) ----
  (stannis)-[:KILLED {method:'Shadow creature conjured by Melisandre', year:299}]->(renly),  // A4
  (roose)-[:KILLED {method:'Stabbed at the Red Wedding', year:299}]->(robb),                // A4
  (joffrey)-[:KILLED {method:'Ordered his execution', year:298}]->(eddard),                 // A4
  (tyrion)-[:KILLED {method:'Crossbow', year:300, episode:'S4E10'}]->(tywin),               // A4
  (lothar)-[:KILLED {method:'Stabbed at the Red Wedding', year:299, episode:'S3E9'}]->(talisa),
  (blackWalder)-[:KILLED {method:'Cut her throat at the Red Wedding', year:299, episode:'S3E9'}]->(catelyn),
  (robb)-[:KILLED {method:'Beheaded for murdering prisoners', year:299, episode:'S3E5'}]->(rickard),
  (olenna)-[:KILLED {method:'Poisoned wine at the Purple Wedding', year:300, episode:'S4E2'}]->(joffrey),
  (petyr)-[:KILLED {method:'Pushed through the Moon Door', episode:'S4E7'}]->(lysa),
  (stannis)-[:KILLED {method:'Burned at the stake as a sacrifice (ordered)', episode:'S5E9'}]->(shireen),
  (brienne)-[:KILLED {method:'Executed after the Battle of Winterfell (off-screen)', episode:'S5E10'}]->(stannis),
  (ramsay)-[:KILLED {method:'Stabbed', episode:'S6E2'}]->(roose),
  (euron)-[:KILLED {method:'Thrown from a rope bridge', episode:'S6E2'}]->(balon),
  (ramsay)-[:KILLED {method:'Arrow', episode:'S6E9'}]->(rickon),
  (arya)-[:KILLED {method:'Cut his throat', episode:'S6E10'}]->(walder),
  (arya)-[:KILLED {method:'Killed and baked into a pie', episode:'S6E10'}]->(lothar),
  (arya)-[:KILLED {method:'Killed and baked into a pie', episode:'S6E10'}]->(blackWalder),

// ---- BETRAYED is NOT stored here: it is deduced by inference rule R5.

// ---- ORCHESTRATED / VICTIM_OF (Character -> Event) ----
  (walder)-[:ORCHESTRATED]->(redWedding),       // A4
  (roose)-[:ORCHESTRATED]->(redWedding),        // A4
  (tywin)-[:ORCHESTRATED]->(redWedding),        // A4
  (stannis)-[:ORCHESTRATED]->(renlyDeath),      // A4
  (joffrey)-[:ORCHESTRATED]->(nedExecution),    // A4
  (robb)-[:VICTIM_OF]->(redWedding),            // A4
  (catelyn)-[:VICTIM_OF]->(redWedding),         // A4
  (renly)-[:VICTIM_OF]->(renlyDeath),           // A4
  (eddard)-[:VICTIM_OF]->(nedExecution),        // A4
  (robert)-[:VICTIM_OF]->(robertDeath),         // A4
  (olenna)-[:ORCHESTRATED]->(purpleWedding),
  (petyr)-[:ORCHESTRATED]->(purpleWedding),
  (robb)-[:ORCHESTRATED]->(karstarkExecution),
  (euron)-[:ORCHESTRATED]->(balonDeath),
  (stannis)-[:ORCHESTRATED]->(shireenSacrifice),
  (melisandre)-[:ORCHESTRATED]->(shireenSacrifice),
  (melisandre)-[:ORCHESTRATED {note:'gave birth to the shadow'}]->(renlyDeath),
  (talisa)-[:VICTIM_OF]->(redWedding),
  (joffrey)-[:VICTIM_OF]->(purpleWedding),
  (rickard)-[:VICTIM_OF]->(karstarkExecution),
  (balon)-[:VICTIM_OF]->(balonDeath),
  (shireen)-[:VICTIM_OF]->(shireenSacrifice),

// ---- CAPTURED / SEIZED ----
  (robb)-[:CAPTURED {event:'Battle of the Whispering Wood', year:298}]->(jaime),  // A4
  (theon)-[:SEIZED {year:299, episode:'S2E6'}]->(winterfell),                    // A4
  (ramsay)-[:CAPTURED {event:'Sack of Winterfell', year:299}]->(theon),
  (walder)-[:CAPTURED {event:'Red Wedding', year:299}]->(edmure),
  (roose)-[:SEIZED {note:'named Warden of the North by Tywin', season:5}]->(winterfell),
  (jaime)-[:SEIZED {episode:'S6E8'}]->(riverrun);

// Totals (check with the queries below):
//   92 nodes  = 12 House, 18 Location (15 also :Castle), 47 Character (5 also :King),
//               15 Event (6 also :Battle, 1 of them also :Siege, 2 :Wedding)
//   273 relationships of 21 types
// MATCH (n) RETURN count(n);
// MATCH ()-[r]->() RETURN count(r);

// ===================== Part 2: INSTANCE_OF links =====================
// =====================================================================
// Step 2b: connect every graph node to its ontology class (INSTANCE_OF)
// Run AFTER 01_lpg_create.cypher and AFTER ontology/load_ontology_rdflib_neo4j.py
// Each node is linked to its MOST SPECIFIC class only. The superclass links
// (King -> Character, Siege -> Battle -> Event, ...) are produced by rule R1,
// and the Lord class by rule R6 (see 04_inference_rules.cypher).
// =====================================================================

MATCH (n) WHERE NOT n:Resource
WITH n, CASE
          WHEN n:King    THEN 'King'
          WHEN n:Siege   THEN 'Siege'
          WHEN n:Wedding THEN 'Wedding'
          WHEN n:Battle  THEN 'Battle'
          WHEN n:Castle  THEN 'Castle'
          WHEN n:Actor   THEN 'Actor'
          WHEN n:Character THEN 'Character'
          WHEN n:House     THEN 'House'
          WHEN n:Location  THEN 'Location'
          WHEN n:Event     THEN 'Event'
        END AS cls
MATCH (c:Class {name: cls})
MERGE (n)-[r:INSTANCE_OF]->(c)
ON CREATE SET r.inferred = false, r.source = 'manual'
RETURN cls, count(*) AS linked ORDER BY cls;

// Sanity check: every graph node must have an INSTANCE_OF link (expect 0 rows)
MATCH (n) WHERE NOT n:Resource AND NOT (n)-[:INSTANCE_OF]->()
RETURN labels(n) AS unlinked, n.name AS name;

// ===================== Part 3: inference rules R0-R9 =====================
// =====================================================================
// Step 2d: inference rules (final project version)
// Every relationship created here gets  inferred: true, source: 'inference',
// rule: '<rule id>'.  Hand-written edges get inferred: false, source: 'manual' (R0).
// Run AFTER 02_instance_of.cypher, top to bottom (the order matters: rules are chained).
//
//   R0  provenance marking (explicit edges)
//   R6  HEAD_OF a house                       => INSTANCE_OF Lord        (classification)
//   R1  INSTANCE_OF C, C subClassOf* D         => INSTANCE_OF D           (transitive, rdfs9)   <- uses R6
//   R2  opposite sides of the same battle      => ENEMY_OF
//   R3  ALLIED_WITH                            => reverse ALLIED_WITH     (symmetry)
//   R4  common parent                          => SIBLING_OF
//   R5  servant acts against his king          => BETRAYED
//   R7  PARENT_OF chain of length >= 2         => ANCESTOR_OF             (transitive)
//   R8  SIBLING_OF + PARENT_OF                 => UNCLE_OR_AUNT_OF        (chained on R4)
//   R9  ENEMY_OF + MEMBER_OF                   => House FOUGHT_AGAINST House (chained on R2)
//
// Expected new edges (checked offline with tools/kgmodel.py):
//   R6 16, R1 29, R2 19, R3 6, R4 25, R5 4, R7 15, R8 31, R9 9   = 154
// =====================================================================

// R0 – mark all hand-written relationships (incl. INSTANCE_OF) as explicit
MATCH (a)-[r]->(b)
WHERE NOT a:Resource AND r.inferred IS NULL
SET r.inferred = false, r.source = coalesce(r.source, 'manual');


// R6 – classification: the head of a noble house is a Lord
MATCH (n:Character)-[:HEAD_OF]->(:House)
WITH DISTINCT n
MATCH (c:Class {name:'Lord'})
WHERE NOT (n)-[:INSTANCE_OF]->(c)
MERGE (n)-[r:INSTANCE_OF]->(c)
ON CREATE SET r.inferred = true, r.source = 'inference', r.rule = 'R6-head-of-house-is-Lord'
RETURN count(r) AS r6_created;


// R1 – RDFS subclass entailment (rdfs9), transitive over subClassOf*:
//      x INSTANCE_OF C  and  C subClassOf+ D   =>  x INSTANCE_OF D
//      Runs after R6, so the new Lords also become Characters.
MATCH (n)-[:INSTANCE_OF]->(:Class)-[:subClassOf*1..]->(sup:Class)
WHERE NOT n:Resource AND NOT (n)-[:INSTANCE_OF]->(sup)
WITH DISTINCT n, sup
MERGE (n)-[r:INSTANCE_OF]->(sup)
ON CREATE SET r.inferred = true, r.source = 'inference', r.rule = 'R1-rdfs9-subClassOf'
RETURN count(r) AS r1_created;


// R2 – opposing sides of the same battle  =>  ENEMY_OF  (one edge per pair, symmetric)
MATCH (a:Character)-[fa:FOUGHT_IN]->(b:Battle)<-[fc:FOUGHT_IN]-(c:Character)
WHERE fa.side <> fc.side AND elementId(a) < elementId(c)
WITH a, c, collect(DISTINCT b.name) AS battles
MERGE (a)-[e:ENEMY_OF]-(c)
ON CREATE SET e.inferred = true, e.source = 'inference', e.rule = 'R2-opposing-sides-of-battle', e.battles = battles
RETURN count(e) AS r2_created;


// R3 – symmetric completion of ALLIED_WITH (copies basis / status)
MATCH (a:House)-[r:ALLIED_WITH]->(b:House)
WHERE NOT (b)-[:ALLIED_WITH]->(a)
MERGE (b)-[n:ALLIED_WITH]->(a)
ON CREATE SET n += properties(r), n.inferred = true, n.source = 'inference', n.rule = 'R3-symmetric-ALLIED_WITH'
RETURN count(n) AS r3_created;


// R4 – common parent  =>  SIBLING_OF (one edge per pair; explicit siblings are kept)
MATCH (p:Character)-[:PARENT_OF]->(a:Character),
      (p)-[:PARENT_OF]->(b:Character)
WHERE elementId(a) < elementId(b)
WITH a, b, collect(DISTINCT p.name) AS parents
WHERE NOT (a)-[:SIBLING_OF]-(b)
MERGE (a)-[s:SIBLING_OF]->(b)
ON CREATE SET s.inferred = true, s.source = 'inference', s.rule = 'R4-common-parent', s.commonParents = parents
RETURN count(s) AS r4_created;


// R5 – a servant who acts against the king he serves  =>  BETRAYED
MATCH (a:Character)-[:SERVES]->(k:King)
WITH a, k,
     [(a)-[:ORCHESTRATED]->(e:Event)<-[:VICTIM_OF]-(k) | 'orchestrated ' + e.name] +
     [(a)-[:KILLED]->(k)                               | 'killed ' + k.name] +
     [(a)-[:SEIZED]->(l:Location)<-[:RULES_FROM]-(k)   | 'seized ' + l.name] AS evidence
WHERE size(evidence) > 0
MERGE (a)-[b:BETRAYED]->(k)
ON CREATE SET b.inferred = true, b.source = 'inference', b.rule = 'R5-servant-acts-against-king', b.evidence = evidence
RETURN a.name AS traitor, k.name AS king, evidence;


// R7 – transitive rule: a chain of 2+ PARENT_OF edges  =>  ANCESTOR_OF
//      (only hand-written PARENT_OF edges are followed)
MATCH p = (a:Character)-[:PARENT_OF*2..]->(d:Character)
WHERE all(x IN relationships(p) WHERE x.source = 'manual')
WITH a, d, min(length(p)) AS generations
MERGE (a)-[r:ANCESTOR_OF]->(d)
ON CREATE SET r.inferred = true, r.source = 'inference', r.rule = 'R7-transitive-PARENT_OF', r.generations = generations
RETURN count(r) AS r7_created;


// R8 – CHAINED on R4: sibling of a parent  =>  UNCLE_OR_AUNT_OF
//      uses both explicit SIBLING_OF edges and the ones inferred by R4
MATCH (u:Character)-[:SIBLING_OF]-(p:Character)-[:PARENT_OF]->(c:Character)
WHERE u <> c AND NOT (u)-[:PARENT_OF]->(c)
WITH u, c, collect(DISTINCT p.name) AS via
MERGE (u)-[r:UNCLE_OR_AUNT_OF]->(c)
ON CREATE SET r.inferred = true, r.source = 'inference', r.rule = 'R8-sibling-of-parent', r.via = via
RETURN count(r) AS r8_created;


// R9 – CHAINED on R2: members of two different houses were enemies in battle
//      =>  (House)-[:FOUGHT_AGAINST]-(House)   (one edge per pair, symmetric)
MATCH (a:Character)-[e:ENEMY_OF]-(b:Character),
      (a)-[:MEMBER_OF]->(h1:House), (b)-[:MEMBER_OF]->(h2:House)
WHERE elementId(h1) < elementId(h2)
WITH h1, h2,
     collect(DISTINCT CASE WHEN a.name < b.name THEN a.name + ' vs ' + b.name
                           ELSE b.name + ' vs ' + a.name END) AS evidence,
     collect(DISTINCT e.battles[0]) AS battles
MERGE (h1)-[r:FOUGHT_AGAINST]-(h2)
ON CREATE SET r.inferred = true, r.source = 'inference', r.rule = 'R9-house-level-enmity',
              r.evidence = evidence, r.battles = battles
RETURN count(r) AS r9_created;


// ---- Summary of everything that was inferred (expected total: 154) ----
MATCH ()-[r]->() WHERE r.inferred = true
RETURN type(r) AS relType, r.rule AS rule, count(*) AS n
ORDER BY rule;

// ===================== Part 4: indexes =====================
// =====================================================================
// Step 5: performance – range indexes on the most frequently queried properties.
// Almost every chatbot query starts by looking a node up by name
// (e.g. MATCH (c:Character {name:'Robb Stark'})), so `name` is indexed on every
// data label. Class.name is used by the INSTANCE_OF / domain-range queries.
// The notebook (section 6) runs EXPLAIN / PROFILE before and after these.
// =====================================================================
CREATE RANGE INDEX character_name IF NOT EXISTS FOR (n:Character) ON (n.name);
CREATE RANGE INDEX house_name     IF NOT EXISTS FOR (n:House)     ON (n.name);
CREATE RANGE INDEX location_name  IF NOT EXISTS FOR (n:Location)  ON (n.name);
CREATE RANGE INDEX event_name     IF NOT EXISTS FOR (n:Event)     ON (n.name);
CREATE RANGE INDEX class_name     IF NOT EXISTS FOR (n:Class)     ON (n.name);
CREATE RANGE INDEX event_year     IF NOT EXISTS FOR (n:Event)     ON (n.year);
CREATE RANGE INDEX actor_name     IF NOT EXISTS FOR (n:Actor)     ON (n.name);
// relationship-property index used by provenance filters (r.source = 'wikidata', ...)
CREATE RANGE INDEX rel_fought_side IF NOT EXISTS FOR ()-[r:FOUGHT_IN]-() ON (r.side);

// To undo (for the "before" measurement):
// DROP INDEX character_name IF EXISTS; DROP INDEX house_name IF EXISTS; ...
SHOW INDEXES YIELD name, type, labelsOrTypes, properties, state;


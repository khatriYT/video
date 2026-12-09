"""Builds the mall script: 01_PROJECTS/zombie_mall_s1e3/mall_scenes_v2.json + MALL_SCRIPT_v2.md (never overwrites).
Each scene: (chapter, day, type, narration, shows, onscreen, sfx, music, sources)."""
import json
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../01_PROJECTS/zombie_mall_s1e3")
SOURCES = {
    "F1": {"claim": "Southdale Center in Edina, Minnesota, opened on 8 October 1956 and is widely credited as the first fully enclosed, climate-controlled shopping mall in the United States; designed by Victor Gruen, built to keep about 75 F all year (History.com; Wikipedia)",
           "url": "https://www.history.com/this-day-in-history/october-8/first-shopping-mall", "url2": "https://en.wikipedia.org/wiki/Southdale_Center"},
    "F2": {"claim": "Sylvan Goldman introduced the shopping cart, inspired by a folding chair, at his Humpty Dumpty supermarkets in Oklahoma City on 4 June 1937; at first shoppers ridiculed it and would not use it (Smithsonian; History.com)",
           "url": "https://www.smithsonianmag.com/history/industrious-grocer-1930s-wanted-make-easier-customers-buy-more-just-needed-push-180987633/", "url2": "https://www.history.com/news/shopping-cart-inventor-sylvan-goldman-supermarkets"},
    "F3": {"claim": "Peter Durand patented food canning in 1810; the first can openers came decades later (Robert Yeates, England, 1855; Ezra Warner, US patent 19,063, 1858); early cans were opened with knives, bayonets, or a hammer and chisel (Smithsonian; Wikipedia)",
           "url": "https://www.smithsonianmag.com/smart-news/why-can-opener-wasnt-invented-until-almost-50-years-after-can-180964590/", "url2": "https://en.wikipedia.org/wiki/Can_opener"},
    "F4": {"claim": "'Escalator' was an Otis Elevator Company trademark until 1950, when the US Patent Office ruled it had become a generic word (Haughton Elevator Co. v. Seeberger) (Wikipedia: list of generic trademarks)",
           "url": "https://en.wikipedia.org/wiki/List_of_generic_and_genericized_trademarks"},
    "F5": {"claim": "The 'Gruen transfer' is the moment shoppers, surrounded by an intentionally confusing layout, lose track of what they came for; named after Victor Gruen, who later disowned what malls had become (Wikipedia: Gruen transfer)",
           "url": "https://en.wikipedia.org/wiki/Gruen_transfer"},
    "F6": {"claim": "Mall of America in Minnesota has a gross area of about 4.87 million sq ft, which its owners say could hold seven Yankee Stadiums (Wikipedia; Across magazine citing owner Triple Five)",
           "url": "https://en.wikipedia.org/wiki/Mall_of_America", "url2": "https://www.across-magazine.com/the-minnesota-giant-expands/"},
    "F7": {"claim": "As a rough rule of thumb a person can survive about three days without water; it varies with the person, and heat shortens it (Healthline; Medical News Today; Wikipedia: Rule of threes)",
           "url": "https://www.healthline.com/health/food-nutrition/how-long-can-you-live-without-water", "url2": "https://en.wikipedia.org/wiki/Rule_of_threes_(survival)"},
}
CHAR = {"hero": "you: shopper in a grey hoodie, red scarf, came in for a phone charger",
        "maya": "40s, mall security guard, navy uniform, radio, keys, big torch; calm and practical",
        "ray": "60s, cook at Bun & Bao, white jacket, checked trousers, grey moustache; jokes when scared",
        "leo": "15, skater, yellow bolt T-shirt, green overshirt, headphones, skateboard; fast and nervous"}

S = [
# ---- hook (day 22)
("Hook: Day 22", 22, "hook", "Day twenty-two. Three hundred of the dead are pressed against the front doors of Harbour Point Shopping Centre.", "Low angle through the barricade: faces and palms pressed to the taped glass, eyes glowing", ["300"], ["glass creak", "groans"], "Z1 dread drone", []),
("Hook: Day 22", 22, "hook", "The glass was built to keep out rain and cold. Tonight, a long white crack is crawling across it.", "Close-up: a crack spreading across the glass behind the tape X", [], ["glass crack"], None, []),
("Hook: Day 22", 22, "hook", "Eight days until the rescue helicopter lands on the roof. Four people. One mall.", "Wide: the four survivors behind the trolley barricade, torch beam on the doors", ["8 DAYS"], ["heartbeat"], None, []),
("Day 0: the charger", 0, "story", "Twenty-two days ago, you only came in for a phone charger.", "Day: hero walks into the bright atrium with a shopping bag, crowds of shoppers", [], ["mall chatter"], "Z2 mall bright", []),
# ---- day 0
("Day 0: the charger", 0, "story", "Day zero. Saturday afternoon, the busiest day of the year. You're in the queue at PhoneFix when a man on the escalator falls forward and doesn't put out his hands.", "Hero in the PhoneFix queue; on the escalator a shopper topples", [], ["escalator hum", "thud"], None, []),
("Day 0: the charger", 0, "story", "He gets up wrong. His head hangs to one side. Then he turns towards the food court and starts to walk.", "The first zombie stands at the foot of the escalator, head tilted, shuffling", [], ["groan"], "Z3 sting", []),
("Day 0: the charger", 0, "story", "Maya, the security guard, is already moving. One hand on her radio, the other on the big red button behind the information desk.", "Maya runs to the information desk, presses a red button", [], ["radio static", "button"], None, []),
("Day 0: the charger", 0, "story", "Every steel shutter in the building rolls down at once. The front doors lock with a clunk you feel in your teeth.", "Shutters slamming down in a row; door bolts", [], ["shutters", "lock clunk"], None, []),
("Day 0: the charger", 0, "story", "Inside, with you: Ray, the cook from Bun and Bao, still holding a ladle. And Leo, fifteen, who skated in to buy new wheels.", "Character intro: Ray with ladle, Leo with skateboard", ["RAY", "LEO"], ["whoosh"], None, []),
("Day 0: the charger", 0, "story", "Outside the glass, the car park is full of people. They are not running from the dead. They are the dead.", "Through the entrance glass: shoppers in the car park turning, shambling towards the doors", [], ["groans"], None, []),
("Day 0: the charger", 0, "story", "Every phone buzzes at once. 'Stay indoors. Air evacuation from marked rooftops. Day thirty.'", "Phone screen: EMERGENCY ALERT, DAY 30, ROOFTOPS", ["DAY 30"], ["phone alert"], None, []),
("Day 0: the charger", 0, "fact", "The first fully enclosed mall in the United States, Southdale Center in Minnesota, opened in 1956. It was designed to shut the weather out and keep about seventy-five degrees Fahrenheit, all year round.", "Fact card 'REAL': 1956 mall under a glass roof, snow outside, a thermometer at 75F inside", ["REAL", "1956"], ["stamp"], None, ["F1"]),
("Day 0: the charger", 0, "story", "Shopping malls were built to keep the outside world out. Tonight, that's the only good news you've got.", "Night: the atrium lit, the doors locked, dark car park beyond", [], [], None, []),
# ---- day 1
("Day 1: the cameras", 1, "story", "Day one. Maya takes you into the security office: twelve screens, one for every camera in the building.", "Security office: wall of 12 CCTV monitors, Maya at the desk", [], ["computer hum"], "Z4 tension", []),
("Day 1: the cameras", 1, "story", "Nine of them show nothing but the dead. The car park. The bus stop. The loading dock at the back.", "Close-up of monitors: crowds on each screen, counter ticking up", [], ["static"], None, []),
("Day 1: the cameras", 1, "story", "Three show the inside. Empty corridors, an empty food court, and a cinema still playing a film to nobody.", "Monitors: empty food court, cinema with a film flickering on screen", [], [], None, []),
("Day 1: the cameras", 1, "story", "Maya pins a map of the mall to the wall. 'Two hundred shops,' she says. 'Two floors. One roof. We're going to need all of it.'", "Maya pins the mall directory map; she circles the roof", ["ROOF"], ["paper rustle"], None, []),
("Day 1: the cameras", 1, "story", "That night, Leo tries to call his mum. Straight to voicemail. He sits by the fountain and doesn't talk for an hour. Ray brings him a bun, and for once doesn't make a joke.", "Night atrium: Leo alone on the fountain rim with his phone, Ray offering a bun", [], ["phone beep"], "Z8 sad", []),
# ---- day 2
("Day 2: water", 2, "story", "Day two. The taps in the toilets cough, spit brown water, and stop.", "Toilet sink: tap spluttering, then dry", [], ["tap sputter"], None, []),
("Day 2: water", 2, "fact", "Water is the first thing that runs out. As a rough rule, a person can survive only about three days without it, and in the heat it can be less.", "Fact card 'REAL': a water drop with a 3-day calendar, sun making it shorter", ["REAL", "3 DAYS"], ["stamp"], None, ["F7"]),
("Day 2: water", 2, "story", "The food court has two fridges full of drinks. Ray counts them. 'Four hundred bottles,' he says. 'Fizzy, mostly.'", "Ray counting bottles in the drinks fridge, notebook in hand", ["400"], ["fridge hum"], None, []),
("Day 2: water", 2, "story", "Leo points up. The glass roof over the atrium is one huge gutter. When it rains, all of it pours into the drains.", "Low angle: rain on the skylight, water running to the gutters", [], ["rain"], None, []),
("Day 2: water", 2, "choice", "Do you drink the fridges dry? Or climb onto the roof to catch the rain?", "Choice cards: A 'DRINK THE FRIDGES' / B 'CATCH THE RAIN'", ["A: DRINK THE FRIDGES", "B: CATCH THE RAIN"], ["clock tick x2"], None, []),
("Day 3: the roof", 3, "story", "You climb. The maintenance hatch opens onto a flat roof the size of three football pitches.", "Hatch opening onto the roof: wide flat roof, car-park ramps, sky", [], ["hatch creak", "wind"], "Z5 hope", []),
("Day 3: the roof", 3, "story", "Leo drags up every bucket, storage box and paddling pool from the toy shop and lines them up under the gutters.", "Roof: rows of buckets and kiddie pools under gutter outlets", [], ["plastic clatter"], None, []),
("Day 3: the roof", 3, "story", "That night it pours. By morning, you have three hundred litres of clean rainwater.", "Dawn: brimming buckets, hero grinning", ["300 L"], ["rain"], None, []),
("Day 3: the roof", 3, "rehook", "But from up there, you can see the whole town. And every street is moving.", "Wide from the roof: the town, every street full of slow figures", [], ["stinger"], "Z6 rehook", []),
# ---- day 4-5 food
("Day 4: camp", 4, "story", "Day four. You pick a home. The security office has a steel door and the only key. You drag in sleeping bags from the outdoor shop.", "Security office turned bedroom: sleeping bags, pillows, monitors glowing", [], ["zip"], None, []),
("Day 4: camp", 4, "story", "Maya draws one line on the whiteboard for every day. 'So we don't lose count,' she says. 'People in sieges always lose count.'", "Whiteboard: four tally marks, Maya's marker", ["IIII"], ["marker squeak"], None, []),
("Day 5: food", 5, "story", "Day five. Food. Fresh Market, the supermarket at the end of the ground floor, is full of tins.", "Supermarket aisle: shelves of tins and jars", [], ["fluorescent buzz"], None, []),
("Day 5: food", 5, "story", "Beans, soup, peaches, spam. Hundreds of them. But the can openers are in the kitchenware shop, and the kitchenware shop is full of the dead.", "Through a shop window: dead shoppers among pans and knives", [], ["groans"], None, []),
("Day 5: food", 5, "fact", "That's not new. The tin can was patented in 1810. The first can openers came about fifty years later. Before that, people opened cans with knives, bayonets, or a hammer and chisel.", "Fact card 'REAL': 1810 can and soldier with hammer and chisel, 1858 opener", ["REAL", "1810"], ["stamp"], None, ["F3"]),
("Day 5: food", 5, "story", "So Ray borrows a hammer and a screwdriver from the hardware shop. 'Old school,' he says, and opens a tin of peaches in four hits.", "Ray hammering a screwdriver into a tin; peach juice spurts", [], ["hammer tink"], None, []),
("Day 6: food", 6, "story", "Day six. Ray cooks on a camping stove in the food court, like it's still lunch rush. Beans and pasta. Peaches for dessert.", "Food court: Ray at a camping stove, steam, Leo and hero at a table", [], ["sizzle"], "Z5 hope", []),
("Day 6: food", 6, "story", "For an hour, with the shutters down and the lights on, it feels almost normal.", "Warm wide: four people eating, fairy lights from the toy shop", [], ["laughter"], None, []),
# ---- day 7-9 trolleys
("Day 7: the doors", 7, "story", "Day seven. The dead are pushing on the front doors now. Not hard. Just all the time.", "Entrance: crowd pressing, doors flexing slightly", [], ["glass creak", "groans"], "Z4 tension", []),
("Day 7: the doors", 7, "story", "You need a wall behind the glass. And the mall has hundreds of the perfect building block, lined up in the car park and the supermarket.", "Rows of shopping trolleys in the supermarket bay", [], ["trolley rattle"], None, []),
("Day 7: the doors", 7, "fact", "The shopping trolley was invented in 1937 by an Oklahoma grocer called Sylvan Goldman, who got the idea from a folding chair. At first, shoppers refused to use them.", "Fact card 'REAL': folding chair turning into a cart, 1937, shoppers frowning", ["REAL", "1937"], ["stamp"], None, ["F2"]),
("Day 8: the wall", 8, "story", "Day eight. Fifty trolleys, nested and roped together. Then tables from the food court, turned on their sides like shields.", "Entrance: trolley wall roped with yellow rope, tables on their sides", [], ["trolley crash", "rope"], None, []),
("Day 8: the wall", 8, "story", "Leo adds mannequins from the clothes shops, facing out. 'So they think someone's watching,' he says.", "Leo carrying a mannequin, standing it behind the trolleys", [], ["thud"], None, []),
("Day 9: the wall", 9, "story", "It looks ridiculous. It holds.", "Wide: barricade holding as the crowd presses", [], ["groans"], None, []),
("Day 9: the wall", 9, "story", "Day nine. Maya teaches you the mall's radio codes. Code red means fire. Code black means the dead. She admits she made the second one up.", "Security office: Maya holding the radio, a code list on the whiteboard", ["CODE BLACK"], ["radio static"], None, []),
# ---- day 10-11 lost
("Day 10: lost", 10, "story", "Day ten. Leo goes to the toy shop for batteries, and doesn't come back.", "Security office: Leo's empty sleeping bag, clock", [], ["clock tick"], "Z4 tension", []),
("Day 10: lost", 10, "story", "You find him an hour later, on the top floor, walking in circles past the same three shops.", "Top floor corridor: Leo turning, same signs repeating", [], ["footsteps"], None, []),
("Day 10: lost", 10, "fact", "That's on purpose. Mall designers even have a name for it: the Gruen transfer. The moment a confusing layout makes shoppers forget what they came for. It's named after Victor Gruen, the mall's own inventor, who later said he hated what malls had become.", "Fact card 'REAL': maze-like mall plan, a shopper with spiral eyes", ["REAL", "GRUEN TRANSFER"], ["stamp"], None, ["F5"]),
("Day 10: lost", 10, "story", "So Maya paints arrows on the floor in red marker. Every one points home.", "Floor: hand-drawn red arrows leading to the security office", [], ["marker squeak"], None, []),
("Day 11: lost", 11, "rehook", "But on the camera that night, one of the dead is standing very still in the cinema. Inside the mall.", "CCTV monitor: a figure in the cinema aisle, not moving", [], ["stinger"], "Z6 rehook", []),
# ---- day 12 power cut
("Day 12: dark", 12, "story", "Day twelve. Midday. Every light in Harbour Point goes out at once.", "Atrium: lights switching off in sequence, darkness", [], ["power down"], "Z7 dark", []),
("Day 12: dark", 12, "story", "The shutters stay down. The fridges go silent. And the escalators stop dead in the middle of the hall.", "Stopped escalator in the dark atrium", [], ["silence"], None, []),
("Day 12: dark", 12, "story", "In the dark, every sound is louder. A dripping tap. A shutter rattling. Your own heartbeat.", "Black frame with a torch circle moving across a shutter", [], ["drip", "heartbeat"], None, []),
("Day 12: dark", 12, "fact", "A stopped escalator is just stairs. 'Escalator' was even a brand name once, owned by the Otis lift company, until 1950, when officials ruled it had become an everyday word.", "Fact card 'REAL': escalator with a TM badge being peeled off, 1950", ["REAL", "1950"], ["stamp"], None, ["F4"]),
("Day 12: dark", 12, "story", "Maya hands out torches from the outdoor shop. Leo finds a box of glow sticks in the toy shop and hangs them on the arrows.", "Night corridor: glow sticks along the red floor arrows, torch beams", [], ["snap"], None, []),
("Day 13: the cinema", 13, "story", "Day thirteen. You have to know what's in the cinema.", "Cinema lobby at night: popcorn machine, posters, dark doorway", [], ["drip"], "Z4 tension", []),
("Day 13: the cinema", 13, "story", "You go in with a torch, Maya behind you. Screen three. Rows of red seats. And at the front, a cinema usher, facing the blank screen.", "Screen 3: torch beam down the aisle, usher zombie at the front, back to you", [], ["heartbeat"], None, []),
("Day 13: the cinema", 13, "story", "She doesn't turn round. You close the doors very, very quietly, and Leo ties the handles together with skateboard laces.", "Hero easing doors closed; laces tied round the handles", [], ["door creak"], None, []),
# ---- day 14-15 Ray
("Day 14: the leak", 14, "story", "Day fourteen. Rain again, but this time the skylight leaks. Water drips into the fountain all night.", "Atrium at night: drips from the skylight into the fountain", [], ["drip"], None, []),
("Day 14: the leak", 14, "story", "Ray sits on the edge of it and tells you about the restaurant he ran for thirty years, before Bun and Bao. He doesn't say if anyone is waiting for him.", "Ray on the fountain rim, ladle in his lap, torch light", [], [], "Z8 sad", []),
("Day 15: alone", 15, "story", "Day fifteen. You do the night watch alone, for the first time. Just you, the cameras, and the sound of hands on glass.", "Security office: hero alone with the monitors, lonely", [], ["glass creak"], None, []),
("Day 15: alone", 15, "story", "Your phone has been dead for three days. You still check it.", "Close-up: hero's hand turning over a dead phone", [], [], None, []),
# ---- day 16 food
("Day 16: six cans", 16, "story", "Day sixteen. Ray lines up what's left from the supermarket on one table. Six cans.", "Food court: six cans in a pyramid, Ray sad, hero pointing", ["6"], ["can clink"], "Z4 tension", []),
("Day 16: six cans", 16, "story", "There's more food in the building. In the cinema kiosk, the hotel kitchen, the staff canteen. All of it behind the dead.", "Map: three red circles behind crowds", [], [], None, []),
("Day 16: six cans", 16, "story", "Leo has an idea. The toy shop has forty remote-control cars, and every one of them has a speaker.", "Toy Planet: shelves of RC cars, Leo holding one up", ["40"], ["toy beep"], None, []),
("Day 16: six cans", 16, "choice", "Do you split up and raid all three kitchens at once? Or use the toys to lead the dead away first?", "Choice cards: A 'SPLIT UP' / B 'USE THE TOYS'", ["A: SPLIT UP", "B: USE THE TOYS"], ["clock tick x2"], None, []),
("Day 17: the toys", 17, "story", "You use the toys. Leo sends three cars down the service corridor, playing a nursery rhyme at full volume.", "Service corridor: RC cars racing away with musical notes", [], ["toy tune"], "Z9 action", []),
("Day 17: the toys", 17, "story", "The dead follow the music like a parade. You and Maya slip into the staff canteen behind them.", "Dead shuffling after the cars; hero and Maya slipping through a door behind", [], ["groans", "footsteps"], None, []),
("Day 17: the toys", 17, "story", "Rice. Flour. Eleven tins of tomatoes. And a whole box of instant noodles.", "Canteen pantry: shelves, hero filling a backpack", ["+14 DAYS"], ["rustle"], None, []),
("Day 17: the toys", 17, "story", "On the way back, the last remote-control car runs out of battery in the middle of the atrium. The music stops. Every head turns towards you.", "Atrium: RC car stops; a crowd of dead turning towards the hero", [], ["music stop", "stinger"], "Z6 rehook", []),
("Day 17: the toys", 17, "story", "Leo skates past at full speed, banging a saucepan, and leads them in a wide loop around the fountain. You have never seen anyone that brave or that loud.", "Leo on his skateboard banging a pan, crowd following round the fountain", [], ["skateboard", "pan bang"], None, []),
# ---- day 18-19
("Day 18: the birthday", 18, "story", "Day eighteen. Ray makes a cake out of instant noodles, peaches, and a candle from the gift shop.", "Food court: weird noodle cake with one candle", [], ["match strike"], "Z5 hope", []),
("Day 18: the birthday", 18, "story", "It's Leo's sixteenth birthday. He didn't tell anyone. Maya read it on his skateboard registration.", "Leo surprised, the three singing quietly", ["16"], ["quiet singing"], None, []),
("Day 19: the crack", 19, "story", "Day nineteen. Three in the morning. A sound like ice breaking.", "Entrance in the dark: a crack starts in the glass", [], ["glass crack"], "Z7 dark", []),
("Day 19: the crack", 19, "story", "The left-hand door has a crack from top to bottom. Behind it, the crowd is ten deep.", "Torch on the crack; crowd ten deep behind", [], ["groans"], None, []),
("Day 19: the crack", 19, "rehook", "Glass doesn't break all at once. It bends, then it cracks, then it goes.", "Extreme close-up: the crack splitting into branches", [], ["stinger"], "Z6 rehook", []),
# ---- day 20-22
("Day 20: the plan", 20, "story", "Day twenty. You can't fix the glass. So you build a second wall behind the first one.", "Hero and Maya dragging shelving units behind the trolleys", [], ["metal scrape"], "Z9 action", []),
("Day 20: the plan", 20, "story", "Shelving from the supermarket. Treadmills from the sports shop. A giant teddy bear from Toy Planet, wedged into the gap.", "Second barricade: shelves, treadmills, a huge teddy", [], ["thud"], None, []),
("Day 21: the plan", 21, "story", "Day twenty-one. Maya climbs to the roof with a tin of yellow paint and paints a giant H on the car park, big enough to see from the sky.", "Roof car park: Maya painting a huge yellow H", ["H"], ["paint roller"], "Z5 hope", []),
("Day 21: the plan", 21, "story", "Leo spends the afternoon beside it with a mirror from the clothes shop, flashing it at the sky every time he hears an engine.", "Roof: Leo with a big mirror flashing sunlight at the sky", [], ["wind"], None, []),
("Day 22: the doors", 22, "story", "Day twenty-two. The night it started. Three hundred of them on the glass, and the crack getting longer.", "Same shot as the hook: faces on the glass, crack spreading", ["300"], ["glass creak", "groans"], "Z1 dread drone", []),
("Day 22: the doors", 22, "story", "Maya counts the cracks. Leo counts the dead. Ray counts the hours until morning.", "Close-ups: Maya with torch, Leo at the camera, Ray at the clock", [], ["clock tick"], None, []),
("Day 22: the doors", 22, "story", "At dawn, the glass is still there. White as frost, held together by tape and luck.", "Dawn light through the cracked, taped glass", [], ["birds"], None, []),
# ---- day 23-25
("Day 23: the size", 23, "story", "Day twenty-three. You walk the whole mall with Maya's map, every corridor, every fire door, every route to the roof.", "Hero and Maya with the big map in the corridor", [], ["footsteps"], None, []),
("Day 23: the size", 23, "fact", "Some malls are enormous. Mall of America in Minnesota is so big its owners say you could fit seven Yankee Stadiums inside it.", "Fact card 'REAL': a giant mall outline with seven baseball stadiums inside", ["REAL", "7 STADIUMS"], ["stamp"], None, ["F6"]),
("Day 23: the size", 23, "story", "Harbour Point is smaller. But at night, with the power off, it feels just as big, and just as lost.", "Dark wide corridor, tiny torch beam", [], [], None, []),
("Day 24: half rations", 24, "story", "Day twenty-four. Half rations. Ray cuts every meal in four, and gives himself the smallest piece without saying so.", "Food court: Ray dividing noodles into four bowls, his is smallest", [], ["spoon clink"], "Z8 sad", []),
("Day 24: half rations", 24, "story", "Maya gives Leo her spare torch. 'You're on lights now,' she says. He sleeps with it switched on.", "Security office: Leo asleep hugging a lit torch", [], [], None, []),
("Day 25: the route", 25, "story", "Day twenty-five. The route is decided. Security office, service corridor, loading dock ramp, roof. Four hundred metres.", "Map with the red route, distance label", ["400 m"], ["marker squeak"], "Z4 tension", []),
("Day 25: the route", 25, "story", "The ramp is the problem. Cars parked on it in a panic, twenty-two days ago, block half the lanes.", "Loading ramp: abandoned cars, a narrow gap", [], ["wind"], None, []),
("Day 26: the ramp", 26, "story", "Day twenty-six. You and Leo push two cars out of the way in neutral, one metre at a time, as quietly as you can.", "Hero and Leo pushing a car down the ramp", [], ["car creak"], None, []),
("Day 26: the ramp", 26, "story", "Halfway up, a car alarm goes off. Every head in the car park turns. You lie flat on the cold concrete for twenty minutes until it stops.", "Ramp: car lights flashing, hero and Leo flat on the ground", [], ["car alarm"], None, []),
("Day 27: the ramp", 27, "story", "Day twenty-seven. Your scarf catches on a wing mirror and tears. You tie the end back on and keep going.", "Close-up: the red scarf tearing, hero knotting it", [], ["fabric rip"], None, []),
("Day 28: rehearsal", 28, "story", "Day twenty-eight. You rehearse the route with the lights off. Six minutes the first time. Four the second. Three, the third.", "Timer on screen: 6:00, 4:10, 3:05; four figures running the corridor", ["3:05"], ["footsteps", "stopwatch"], "Z9 action", []),
("Day 28: rehearsal", 28, "story", "Ray is slowest. His knees aren't what they were. Leo says nothing, and starts carrying Ray's bag.", "Leo taking Ray's bag; Ray grateful", [], [], None, []),
# ---- day 29 choice
("Day 29: last night", 29, "story", "Day twenty-nine. The last night. The doors have held for twenty-nine days.", "Entrance at night: battered doors, glowing eyes behind", [], ["groans"], "Z7 dark", []),
("Day 29: last night", 29, "story", "Ray cooks the last proper meal: rice, tomatoes, and the final tin of peaches, shared four ways.", "Food court by torchlight: four bowls, the last peach tin", [], ["spoon clink"], "Z8 sad", []),
("Day 29: last night", 29, "rehook", "At ten past midnight, the left door finally goes.", "Glass bursting inward into the trolley wall", [], ["glass smash", "stinger"], "Z6 rehook", []),
("Day 29: last night", 29, "story", "The trolleys hold. The second wall holds. But the dead are inside the mall now, between you and the roof.", "Dead squeezing past the barricade into the atrium", [], ["trolley crash", "groans"], None, []),
("Day 29: last night", 29, "choice", "Do you run for the roof now, in the dark? Or barricade the security office and wait for the helicopter's light?", "Choice cards: A 'RUN NOW' / B 'HOLD TILL DAWN'", ["A: RUN NOW", "B: HOLD TILL DAWN"], ["clock tick x2"], None, []),
("Day 30: the roof", 30, "story", "You hold. Steel door locked, desk against it, four people and a torch. The longest six hours of your life.", "Security office: desk against the door, four faces in torchlight", [], ["door thuds"], "Z4 tension", []),
("Day 30: the roof", 30, "story", "Day thirty. Five fifty in the morning. Over the hands on the door, you hear it. Rotor blades.", "Close-up: the hero's face looking up; a faint thud-thud", ["5:50 AM"], ["helicopter far"], None, []),
("Day 30: the roof", 30, "story", "Leo goes first, banging his saucepan down the main corridor to pull the dead one way. Maya opens the door and you run the other.", "Leo running with the pan; hero, Maya, Ray running the other way", [], ["pan bang", "footsteps"], "Z9 action", []),
("Day 30: the roof", 30, "story", "Service corridor. Loading dock. The ramp, three minutes, just like you rehearsed.", "Running up the ramp past the cars, dawn light ahead", [], ["footsteps", "heartbeat"], None, []),
("Day 30: the roof", 30, "story", "The helicopter is on the H, rotors still turning. Maya and Ray get in. You turn round.", "Roof at sunrise: helicopter on the yellow H, hero turning back", [], ["helicopter loud"], None, []),
("Day 30: the roof", 30, "story", "Leo bursts out of the stairwell door, no saucepan, no skateboard, running faster than you've ever seen anyone run.", "Leo sprinting out of the roof door", [], ["door bang"], None, []),
("Day 30: the roof", 30, "story", "You grab his hand. The door closes. Harbour Point gets smaller, and then it's just one grey roof among thousands.", "Aerial: the mall shrinking below, yellow H visible", [], ["helicopter loud"], "Z5 hope", []),
("Ending", 30, "rehook", "The pilot looks back at the four of you and asks: 'Is that everyone?'", "Inside the helicopter: pilot looking back; four survivors exchange a look", [], ["stinger"], "Z6 rehook", []),
("Ending", 30, "outro", "You'd have done it differently. Would you have run in the dark, or waited for the light? Tell me in the comments: A or B?", "A/B cards with the four survivors in the helicopter", ["A or B?"], [], None, []),
("End", 30, "outro", "Next episode: thirty days somewhere new. Subscribe so you're there on day zero.", "End screen: next episode card, subscribe button area", ["NEXT EPISODE"], [], None, []),
]


def hud(day):
    water = 100 if day < 2 else max(15, 95 - day * 3 + (20 if day >= 3 else 0))
    food = max(10, 100 - day * 5 + (30 if day >= 17 else 0))
    glass = 100 if day < 7 else max(10, 100 - (day - 7) * 4 - (20 if day >= 19 else 0))
    return {"water": min(100, water), "food": min(100, food), "barricade": glass}


def main():
    scenes = []
    for i, (ch, day, typ, nar, shows, ons, sfx, music, src) in enumerate(S, 1):
        scenes.append({"chapter": ch, "day": day, "type": typ, "narration": nar, "shots": [shows], "shows": shows,
                       "hud": hud(day), "onscreen": ons, "sfx": sfx, "music": music, "sources": src,
                       "pause_after_s": 2.0 if typ == "choice" else 0.0, "id": f"S{i:02d}"})
    doc = {"episode": "Zombie Outbreak S1E3 (mall)", "title": "Zombie Outbreak: 30 Days Trapped in a Shopping Mall (ANIMATED)",
           "script_version": "v2", "sources": SOURCES, "characters": CHAR,
           "notes": "Harbour Point Shopping Centre and all store names are fictional. F1-F7 are real and shown with REAL stamps.",
           "tts_speed": 0.88, "scenes": scenes}
    jp = os.path.join(P, "mall_scenes_v2.json")
    mp = os.path.join(P, "MALL_SCRIPT_v2.md")
    assert not os.path.exists(jp) and not os.path.exists(mp), "versioned files are never overwritten"
    json.dump(doc, open(jp, "w"), indent=1)
    words = sum(len(s["narration"].split()) for s in scenes)
    est = words / 2.95 / 0.88 + len(scenes) * 0.95 + sum(s["pause_after_s"] for s in scenes) + 20
    out = [f"# {doc['title']}: script v2 (~15 min)", "",
           f"{len(scenes)} scenes · {words} words · narration speed 0.88 · estimated {int(est // 60)}:{int(est % 60):02d} incl. end screen",
           "", "Characters: " + "; ".join(f"**{k}**: {v}" for k, v in CHAR.items()), ""]
    for s in scenes:
        srcs = f"  _(sources: {', '.join(s['sources'])})_" if s["sources"] else ""
        out.append(f"**{s['id']}** [{s['type']}, Day {s['day']}] {s['narration']}{srcs}  \n  _shows:_ {s['shows']}")
    out += ["", "## Sources (REAL facts)"] + [f"- **{k}**: {v['claim']}. {v['url']}" + (f" ; {v['url2']}" if 'url2' in v else "")
                                                for k, v in SOURCES.items()]
    open(mp, "w").write("\n".join(out) + "\n")
    print(len(scenes), "scenes,", words, "words, est", round(est), "s")


if __name__ == "__main__":
    main()

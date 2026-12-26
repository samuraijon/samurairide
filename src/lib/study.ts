/**
 * The study behind each page.
 *
 * Every page carries the same structure: introduction (background, prior art,
 * gap, problem, aims, objectives, hypothesis), methods, results, discussion,
 * conclusion. Chart entries state the axes in words, because
 * a reader should not have to guess what the vertical axis measures.
 */

import h4Results from '../../analysis/respiratory-rate/results.json';
import durabilityResults from '../../analysis/durability/results.json';
import ttResults from '../../analysis/tt-pacing/results.json';

const h4F = h4Results.figures;
const h4BelowExercise = h4F.coverage_sessions.value - h4F.coverage_recovery_above_exercise.value;
const durabilityF = durabilityResults.figures;
const ttF = ttResults.figures;

export interface ChartStudy {
  background: string;
  priorArt: string;
  gap: string;
  problem: string;
  aim: string;
  objectives: string[];
  hypothesis: string;
  axes: string;
  derivation: string;
  limits: string;
  results: string[];
  discussion: string[];
  conclusion: string;
}


export const chartStudies: Record<string, ChartStudy> = {
  '/charts/femmes-prizes/': {
    background:
      'The Tour de France Femmes returned in 2022 and runs nine stages. ASO prints its prize schedule in the race regulation, as it does for the men.',
    priorArt:
      'The men\'s Tour schedule is charted (CH-062); the women\'s regulation is held as a PDF (DS-013) and was not yet parsed.',
    gap:
      'The project could not say how the women\'s fund compares, because no women\'s prize table had been read.',
    problem: 'How is the women\'s Tour prize money split, and how does the fund compare with the men\'s?',
    aim: 'Read the seven prize lines and compare the fund with the men\'s Tour.',
    objectives: [
      'Read section 8 of the ASO regulation.',
      'Check the lines against the printed summary and the 1.82% union tax.',
      'Compare the total, the winner\'s prize and the stage prize with the men\'s race.',
    ],
    hypothesis: 'The women\'s fund will be a small fraction of the men\'s, with a similar internal shape.',
    axes: 'Category axis: prize category. Value axis: prize money in euro.',
    derivation:
      'Seven lines from the 2025 ASO regulation; femmes-prizes.csv (DT-073) from scripts/femmes_prizes.py, which stops unless the lines, summary and tax agree.',
    limits:
      'One edition, one race, before tax and team shares. The Giro Women and the Vuelta Femenina are charted in CH-066. Nine stages against 21 for the men.',
    results: [
      'The fund is €259,430, or 11.3% of the men\'s €2,305,250.',
      'The general classification takes €118,300, 45.6%; stage placings €90,000, 34.7%.',
      'The winner takes €50,000 against €500,000; a stage win €4,000 against €11,000.',
    ],
    discussion: [
      'The internal shape is close to the men\'s race: a final ranking and stages take about 80% of the pot in both.',
      'Per racing day the gap narrows but stays wide: about €28,800 against €109,774.',
    ],
    conclusion: 'The women\'s Tour pays a tenth of the men\'s fund, with the same shape inside it.',
  },
  '/charts/women-share/': {
    background:
      'ASO runs the Tour and the Vuelta; RCS Sport runs the Giro. Each prints a prize table for the men and the women in separate regulations. Reading all three for 2025 shows what the women’s races pay against the men’s.',
    priorArt:
      'The women’s Tour fund was charted by category (CH-065). The Vuelta Femenina regulation was held as a PDF (DS-014), and the Giro Women roadbook (DS-015) was not yet parsed.',
    gap:
      'Two ASO races gave two ratios. A third race, run by a different organiser, tests whether the small share is a rule or a coincidence.',
    problem: 'What share of the men’s prize fund do the three women’s grand tours pay in 2025?',
    aim: 'Read the Vuelta Femenina table and the Giro Women summary, and compare all three women’s funds with the men’s funds of the same year.',
    objectives: [
      'Rebuild the Vuelta Femenina total from its stage and classification columns.',
      'Check it against the printed total of 131,020.',
      'Read the fourteen Giro Women lines and check them against the printed 250,000.',
      'Compare all three women’s funds with DT-071 and state the per-day rate.',
    ],
    hypothesis: 'The three women’s funds will sit at a similar small share of the men’s, and shorter races will explain part but not all of the gap.',
    axes: 'Category axis: race. Value axis: prize fund in euro, men’s bar above women’s bar.',
    derivation:
      'Men’s totals from DT-071, women’s Tour from DT-073, Giro Women from DT-075, Vuelta Femenina rebuilt by scripts/women_share.py from its 7 stage columns and 9 classification columns; women-share.csv (DT-074).',
    limits:
      'Three races, one year, before tax and team shares. The Giro Women prints one total, with no separate tax line. Stage counts differ, so the per-day figures are the fairer comparison.',
    results: [
      'The women’s Tour takes 259,430, 11.3% of 2,305,250; the Giro Women 250,000, 15.3% of 1,636,460; La Vuelta Femenina 131,020, 11.7% of 1,115,775.',
      'Per racing day the women earn 28,826 against 109,774 in the Tour, 31,250 against 77,927 in the Giro, and 18,717 against 53,132 in the Vuelta.',
      'The gap is 2,045,820 in the Tour, 1,386,460 in the Giro and 984,755 in the Vuelta.',
    ],
    discussion: [
      'Three budgets from two organisers land between 11.3% and 15.3%, which suggests a share rule rather than a per-race negotiation.',
      'The shorter race explains part of the gap; the per-day rate still shows a difference of two and a half to four times.',
    ],
    conclusion: 'All three women’s grand tours pay between a ninth and a sixth of the men’s fund, and a shorter calendar explains only part of it.',
  },
  '/charts/women-series/': {
    background:
      'ASO publishes a prize schedule in every race regulation. Reading the 2024 and 2025 editions of the same two women’s races shows whether the share of the men’s fund moves when the calendar changes.',
    priorArt:
      'The 2025 snapshot across three women’s races is CH-066. The 2024 Tour Femmes and Vuelta Femenina regulations were held as PDFs (DS-017) and were not yet parsed.',
    gap:
      'One year cannot separate a budget rule from a one-off. A second year of the same races tests whether the share is stable.',
    problem: 'Did the women’s share of the men’s prize fund change between 2024 and 2025?',
    aim: 'Read the four 2024 ASO regulations, check each printed total, and compare the share with the 2025 figures.',
    objectives: [
      'Read and check the Tour, Tour Femmes, Vuelta and Vuelta Femenina totals for 2024.',
      'Rebuild the Vuelta and Vuelta Femenina totals from their own lines.',
      'Compare the share with DT-074 for 2025 and state the per-day rate.',
    ],
    hypothesis: 'The share will stay within about one point, because the funds are set as a fraction of the men’s budget.',
    axes: 'Category axis: edition year, 2024 and 2025. Value axis: women’s fund as a share of the men’s, in per cent.',
    derivation:
      'Four ASO 2024 regulations checked by scripts/women_series.py, plus DT-074 for 2025; women-series.csv (DT-076).',
    limits:
      'Two races, two years, before tax and team shares. The Giro Women is absent because only its 2025 edition has a citable organiser file. Stage counts changed, so the share is the comparable figure.',
    results: [
      'The Tour Femmes share rose from 10.73% (246,860 of 2,301,200) to 11.25% (259,430 of 2,305,250).',
      'The Vuelta Femenina share fell from 12.27% (137,380 of 1,119,760) to 11.74% (131,020 of 1,115,775).',
      'Both changes are half a point, while the funds moved by thousands of euro in opposite directions.',
    ],
    discussion: [
      'A stable share in two years and two races supports the budget-rule reading from CH-066.',
      'The fund follows the stage count: the Tour added a stage and rose, the Vuelta lost one and fell.',
    ],
    conclusion: 'The women’s share held at about an eighth of the men’s fund in both years, whatever the stage count.',
  },
  '/charts/prize-series/': {
    background:
      'A prize fund is set before each edition and printed in the regulation. Comparing editions shows whether the money grows with the sport.',
    priorArt:
      'Six official regulations are held: Tour 2019, 2021 and 2025; Vuelta 2019 and 2025; Giro 2025. Each prints its own total.',
    gap:
      'The project had one year of prize money. A single year cannot say whether the fund grows, falls or stands still.',
    problem: 'Have the grand tour prize funds grown since 2019?',
    aim: 'Read six regulations and draw the fund for each edition on one scale.',
    objectives: [
      'Download the regulation of each edition from the organiser.',
      'Check each document\'s prize lines against its printed total.',
      'Leave the Giro 2019 and 2021 gap open rather than estimate it.',
    ],
    hypothesis: 'The funds will rise with the sport\'s revenue, at least in cash terms.',
    axes: 'Category axis: edition year, 2019 to 2025. Value axis: prize fund in euro.',
    derivation:
      'One row per race and edition from the regulations; prize-series.csv (DT-072) from scripts/prize_series.py, which stops on any mismatch.',
    limits:
      'Cash, not real terms. Six editions, not a full history. The Giro has one point. Before tax and team shares.',
    results: [
      'The Tour paid 2,291,700 in 2019, 2,288,450 in 2021 and 2,305,250 in 2025: +0.6% over six years.',
      'The Vuelta paid 1,120,000 in 2019 and 1,115,775 in 2025: −0.4%.',
      'The Giro paid 1,636,460 in 2025, its only held year.',
    ],
    discussion: [
      'A flat cash fund is a real cut once prices are counted, so the organisers did not grow the prize with the sport.',
      'The 2021 dip fits the COVID year, but two points cannot prove a cause.',
    ],
    conclusion: 'The grand tour prize funds have stood still in cash terms since 2019.',
  },
  '/charts/grand-tour-prizes/': {
    background:
      'The three grand tours are run by two organisers: ASO owns the Tour and the Vuelta, RCS owns the Giro. Each prints a prize schedule in its own regulation, in its own layout.',
    priorArt:
      'The 2025 Tour, Giro and Vuelta regulations are held as PDFs (DS-011). The Tour schedule was already charted by category in CH-062.',
    gap:
      'A three-race comparison was blocked because the Giro publishes a second special pot and the Vuelta does not. A raw total would have compared three different things.',
    problem: 'How much prize money does each 2025 grand tour pay, once each special pot is kept separate?',
    aim: 'Split each race into core prize fund and special pot, then compare the three funds on one scale.',
    objectives: [
      'Read each regulation and find its own prize summary.',
      'Split core and special money without mixing them.',
      'Check every split against the printed total in the same document.',
    ],
    hypothesis: 'The Tour will pay most, the Giro will sit between once its special pot is counted, and the Vuelta will pay least.',
    axes: 'Category axis: race. Value axis: prize fund in euro, split into core and special pot.',
    derivation:
      'One row per race from the three 2025 regulations; grand-tour-prizes.csv (DT-071) from scripts/grand_tour_prizes.py, which stops if a split does not match the printed total.',
    limits:
      'One year, three races, before tax and team shares. The women\'s tours are not included. The special pots are built differently and are labelled as such.',
    results: [
      'The Tour pays €2,305,250, the Giro €1,636,460 and the Vuelta €1,115,775.',
      'The Giro is 71.0% of the Tour once its 768,950 special pot is counted; the Vuelta is 48.4%.',
      'The Giro winner takes €265,668, the Tour winner €500,000 and the Vuelta winner €150,000. A stage win is about €11,000 in all three.',
    ],
    discussion: [
      'Keeping the special pot apart changes the ranking of the Giro: on regular prizes alone it would look like half its real fund.',
      'A stage win is the most equal line in the three schedules, within 0.1% of each other.',
    ],
    conclusion: 'The Tour pays the most, the Giro sits at 71% once its special pot is counted, and the Vuelta at 48%.',
  },
  '/charts/tour-prizes/': {
    background:
      'A grand tour pays prize money to the first riders of every stage and of the final classifications. The organiser publishes the schedule in its race regulation, a PDF that every team receives before the start.',
    priorArt:
      'ASO prints a general summary of the 2025 prize money in the Tour regulation. The project had no prize table at all, because earlier passes called the PDFs closed and stopped.',
    gap:
      'The money question (E1–E3) had no rows. The schedule was public the whole time, in a file that a machine can read once the download is made.',
    problem: 'How is the Tour de France prize money split between the classifications, and how much reaches the winner?',
    aim: 'Read the eight prize lines from the 2025 ASO regulation and show their share of the pot.',
    objectives: [
      'Download the 2025 regulation and keep its hash.',
      'Read the eight summary lines and the printed total.',
      'Refuse to write the table unless the lines sum to the printed total.',
    ],
    hypothesis: 'The final general classification will take about half the money, and stage placings will take a quarter.',
    axes: 'Category axis: prize category. Value axis: prize money in euro.',
    derivation:
      'Eight lines from the general summary of the 2025 ASO regulation; tour-prizes.csv (DT-070) from scripts/tour_prizes.py, which stops if the sum differs from €2,305,250.',
    limits:
      'One edition, one race, before tax and team sharing. The Giro and Vuelta regulations are held but not charted, because their pots are built differently.',
    results: [
      'The final general classification takes €1,138,800, 49.4% of €2,305,250.',
      'Stage placings take €601,650, 26.1%; the team classification takes €178,800, 7.8%.',
      'The winner takes €500,000, 21.7% of the pot. ASO adds €272,481 in tax, so the regulation totals €2,577,731.',
    ],
    discussion: [
      'The pot is a pyramid: a final ranking pays half, and a stage win (€11,000) beats every GC place below seventh.',
      'A prize table is not pay. Teams share the money and the state taxes it, so the table cannot say what a rider keeps.',
    ],
    conclusion: 'Half the Tour prize money is decided in Paris, and the winner alone takes a fifth of the pot.',
  },
  '/charts/bike-share/': {
    background:
      'A bicycle-sharing system is a city fleet that a rider borrows for a short trip. The first modern schemes ran in the 1990s; the idea spread worldwide after 2005.',
    priorArt:
      'Wikipedia keeps a sortable list of systems by country, city, name, operator, launch year and closure. The project had no bike-share table of its own.',
    gap:
      'The branch page claimed bike-share as a topic but held no rows, so no chart could say when the idea spread or when it stopped spreading.',
    problem: 'When did cities start bike-share systems, and how many of them have closed?',
    aim: 'Count the systems in the Wikipedia list by launch year, 2001–2025, and mark the ones the page lists as discontinued.',
    objectives: [
      'Fetch the page wikitext and keep its hash.',
      'Take one row per table row with a launch date; read the year from the date field.',
      'Split each year into still listed and marked discontinued, and state how many rows have no date.',
    ],
    hypothesis: 'The launch count will rise to a peak around 2010–2014 and then fall, with a growing closed share.',
    axes: 'Category axis: year the system started, 2001–2025. Value axis: systems launched that year.',
    derivation:
      'One row per row of the Wikipedia table with a launch year; bike-share-launches.csv (DT-069) from scripts/bike_share_wikipedia.py.',
    limits:
      'A hand-built list, not a census. 327 rows have no date. A system deleted from the page is invisible, so the closed count is a floor. One city can have several rows.',
    results: [
      '63 systems started in 2013, the peak, on 20 countries.',
      '57 started in 2010; 18 in 2024 and 2 in 2025.',
      '109 of the 572 dated systems, 19%, are marked discontinued.',
    ],
    discussion: [
      'The shape is a boom and a long tail, not a steady rise: the market matured and consolidated.',
      'The count measures launches, not use. A system that starts and dies within a year still counts once.',
    ],
    conclusion: 'Bike-share spread fastest in 2010–2014 and starts far fewer systems now, while one in five of the dated systems is marked closed.',
  },
  '/charts/riders-per-million/': {
    background:
      'A rider’s country is a field on every result row, and population is a public denominator. Dividing one by the other turns a count into a rate.',
    priorArt:
      'The UCI deposit gives 388,773 ranked road rows in 2019. The World Bank publishes a population total for the same year, under CC BY 4.0.',
    gap:
      'The record had no denominator, so a large country and a small cycling culture could not be compared on the same scale.',
    problem: 'Does a country produce riders in proportion to its size, or do a few small cycling cultures dominate?',
    aim: 'Measure ranked road riders per million people in 2019.',
    objectives: [
      'Count distinct riders by country from the 2019 road rows.',
      'Divide by World Bank population for the same year, through an explicit IOC-to-ISO3 map.',
      'Draw the highest rates among countries with at least 50 riders and name the exclusions.',
    ],
    hypothesis: 'Small cycling cultures will lead the rate, and large countries will rank lower.',
    axes: 'Category axis: country code of the rider. Value axis: ranked road riders per million people (2019).',
    derivation:
      'Distinct (fullname, country) with a 2019 road row, divided by World Bank SP.POP.TOTL 2019; riders-per-million.csv (DT-066).',
    limits:
      'Finishers only. Nationality is the result-row field, not a passport check. Taiwan has no World Bank series. Countries with fewer than 50 riders are not drawn.',
    results: [
      'Luxembourg leads with 143.6 riders per million, on 89 riders and 0.62 m people.',
      'Belgium is second at 71.5, Estonia third at 66.3.',
      'Eritrea, at 47.2, is above the Netherlands at 43.8.',
    ],
    discussion: [
      'Luxembourg and Belgium are dense cycling cultures with a small base, which the rate rewards.',
      'A licence count would be a better denominator for development; the deposit holds results, not licences.',
    ],
    conclusion: 'Belgium and Luxembourg have the most ranked riders per person, and Eritrea is close behind.',
  },
  '/charts/bike-trade/': {
    background:
      'Bicycles cross borders as goods. The balance of exports and imports shows which countries make them and which buy them.',
    priorArt:
      'UN Comtrade publishes HS 8712 trade by reporter and partner. The project already holds manufacturing data for Europe.',
    gap:
      'Manufacturing alone cannot say whether a country makes more bikes than it uses, and the trade rows were never joined to it.',
    problem: 'Does Europe make its own bicycles, or does it buy them from Asia?',
    aim: 'Draw the 2023 trade balance in bicycles for 37 reporters.',
    objectives: [
      'Fetch exports and imports of HS 8712 for 2023 with the world as partner.',
      'Compute exports minus imports in USD for each reporter.',
      'Name the largest surplus and deficit and the limits of a balance.',
    ],
    hypothesis: 'Asian manufacturers will hold large surpluses; European countries will be mixed, with a few net sellers.',
    axes: 'Category axis: country. Value axis: trade balance, USD million (exports − imports).',
    derivation:
      'HS 8712, flows X and M, partner 0, 2023, from the UN Comtrade preview API; balance = exports − imports; bike-trade.csv (DT-067).',
    limits:
      'A value balance, not a count or a market. Entry ports record goods that leave again. A reporter that does not file is absent. The raw extract is not published.',
    results: [
      'China is +$2.37 bn and Taiwan +$1.36 bn; Cambodia is +$397 m.',
      'Portugal is Europe’s largest net seller at +$314 m; Italy is +$148 m.',
      'The United States is −$1.11 bn, Japan −$508 m and the United Kingdom −$253 m.',
    ],
    discussion: [
      'The pattern is assembly in Asia and consumption in Europe and North America.',
      'Germany imports and exports large values and runs a deficit; a balance hides that two-way flow.',
    ],
    conclusion: 'Asia makes the bicycles, Europe and America buy them, and Portugal is the European exception.',
  },
  '/charts/bike-imports/': {
    background:
      'Import weight is the closest open measure to how many bicycles arrive in a country, because HS 8712 gives kilograms rather than units.',
    priorArt: 'The trade table (DT-067) holds the same flows; the World Bank gives the population to divide by.',
    gap: 'A total import figure favours large countries, and no per-person measure was held.',
    problem: 'How much bicycle arrives for each person, and where does it land?',
    aim: 'Measure imported bicycle weight per 1,000 people in 2023.',
    objectives: [
      'Take HS 8712 net weight for 2023 and divide by World Bank population.',
      'Draw the highest 15 countries and label the weight.',
      'Name the entry-port effect and the missing Taiwan series.',
    ],
    hypothesis: 'The countries with the largest ports will lead, not the countries with the most riders.',
    axes: 'Category axis: importing country. Value axis: imported bicycle weight, kg per 1,000 people (2023).',
    derivation: 'HS 8712 import net weight / (population / 1,000); bike-imports.csv (DT-068).',
    limits:
      'Weight is not units. Packaging may be included. A hub records goods that leave again. Taiwan has no population series and is absent.',
    results: [
      'Belgium takes 1,838 kg per 1,000 people, Luxembourg 1,834 and the Netherlands 1,436.',
      'Germany, the largest European importer by weight, is 428 kg per 1,000.',
      'Cambodia appears at 529 kg while also running a trade surplus.',
    ],
    discussion: [
      'Belgium, Luxembourg and the Netherlands are entry points for the European market, so their weight is not their consumption.',
      'Cambodia imports parts and exports bicycles, which is why it appears on both pages.',
    ],
    conclusion: 'The map of bicycle imports follows the map of ports, not the map of riders.',
  },
  '/charts/casualty-hour/': {
    background:
      'Cycling harm has a clock. The commute, the school run and the night out put riders on the road at different hours, and STATS19 records the hour of every collision.',
    priorArt:
      'The Department for Transport publishes the STATS19 casualty and collision tables under the Open Government Licence. Reported casualties are the official count; exposure is published separately and is not joined here.',
    gap:
      'A casualty count per hour is not a risk per hour. No distance or trip denominator is held, so the page cannot say when riding is most dangerous.',
    problem:
      'The hour and the severity of pedal-cycle casualties are both recorded, but they are rarely drawn together.',
    aim: 'Show the count of pedal-cycle casualties by hour, and the KSI share within each hour, for 2023.',
    objectives: [
      'Join every pedal-cycle casualty to its collision row and read the collision time.',
      'Count casualties and KSI in each of the 24 hours.',
      'Name the peak hours and the night-time KSI share, and state the missing denominator.',
    ],
    hypothesis: 'Casualties peak at the commute hours, and the KSI share is higher in the small hours.',
    axes: 'Horizontal: hour of day (collision time, 0–23). Vertical, top panel: casualties per hour. Vertical, bottom panel: KSI share of that hour (%).',
    derivation:
      'Casualty rows with casualty_type = 1 are joined to collision rows on collision_index; hour is read from time HH:MM; KSI = fatal + serious; counts and shares are written to cycling-hour.csv (DT-057).',
    limits:
      'One year (2023). Casualties, not exposure. Reported severity, not adjusted severity. The hour is the collision time, and no cause is coded.',
    results: [
      '17:00 is the busiest hour with 1,421 casualties (9.5%); 08:00 is second with 1,416.',
      'The all-day KSI share is 24.9%.',
      '22:00–05:59 holds 945 casualties (6.3%) at 31.8% KSI.',
    ],
    discussion: [
      'Volume follows the commute, which is the shape of participation rather than the shape of danger.',
      'The night is worse per casualty. Whether it is worse per mile cannot be answered without a distance denominator.',
    ],
    conclusion:
      'Five o’clock is the busiest hour; the small hours are the most severe. The count and the rate point in different directions.',
  },
  '/charts/casualty-month/': {
    background:
      'Cycling is seasonal, so casualties are seasonal. Every STATS19 collision carries a date, and the month follows from it.',
    priorArt:
      'STATS19 is the official Great Britain casualty record and has published a collision date for every year of the series.',
    gap:
      'Monthly counts are often quoted without the length of the month or the severity mix, and one year cannot separate season from weather or reporting change.',
    problem: 'A busy month and a dangerous month are different claims, and the count alone cannot tell them apart.',
    aim: 'Measure casualties per calendar day and the KSI share by month for 2023.',
    objectives: [
      'Read the month from the collision date and count pedal-cycle casualties.',
      'Divide each month by its calendar length so February is not penalised.',
      'Draw the KSI share beside the count and name the limits of one year.',
    ],
    hypothesis: 'Summer months carry the most casualties, and the KSI share does not peak in the darkest months.',
    axes: 'Horizontal: month of collision. Vertical, top panel: casualties per day. Vertical, bottom panel: KSI share of that month (%).',
    derivation:
      'Casualty rows with casualty_type = 1 are joined to collision rows on collision_index; month is read from date DD/MM/YYYY; the monthly count is divided by the days in that month; KSI = fatal + serious; cycling-month.csv (DT-058).',
    limits:
      'One year only, so no three-year mean. Counts follow unmeasured exposure. Per-day division uses the calendar length, not a leap year. Reported severity. No cause is coded.',
    results: [
      'June is busiest at 1,711 casualties, 57.0 a day; December is quietest at 897, 28.9 a day.',
      'May to October holds 58.3% of the year.',
      'August has the highest KSI share at 29.1%, against 24.9% for the year.',
    ],
    discussion: [
      'The seasonal shape is participation: more riders, more casualties.',
      'The higher late-summer KSI share is not explained by darkness; the file has no cause or exposure variable.',
    ],
    conclusion:
      'June hurts the most and December the fewest, but August carries the highest share of serious harm.',
  },
  '/charts/casualty-rural/': {
    background:
      'Rural and urban roads differ in speed, junctions and distance to care, and every STATS19 collision carries an urban or rural flag.',
    priorArt:
      'The DfT reports the area of each collision. Its official factsheet reports counts, not risk per mile.',
    gap:
      'No distance travelled by area is held, so a rural mile cannot be compared with an urban mile. The rural share of casualties and the rural share of serious harm are different numbers.',
    problem: 'The count is urban; the harm is not. A single total hides that split.',
    aim: 'Compare the urban and rural shares of casualties, KSI and deaths in 2023.',
    objectives: [
      'Join every pedal-cycle casualty to its collision row and read urban_or_rural_area.',
      'Compute each area’s share of casualties, KSI and deaths separately.',
      'State that the bars are shares of a total, not rates per mile.',
    ],
    hypothesis: 'Rural areas hold a small share of casualties but a larger share of serious harm and deaths.',
    axes: 'Category axis: the measure (all casualties, KSI, killed). Value axis: that area’s share of the measure (%).',
    derivation:
      'Casualty rows with casualty_type = 1 are joined to collision rows on collision_index; area is urban_or_rural_area; each bar is a share of its own total; cycling-rural.csv (DT-059).',
    limits:
      'One year. Casualties, not exposure. Reporting and response differ by area. Road type and posted limit are not separated here.',
    results: [
      'Rural holds 2,487 of 14,999 casualties (16.6%).',
      'Rural holds 25.2% of KSI and 57.5% of deaths.',
      'The KSI share is 37.7% rural against 22.3% urban.',
    ],
    discussion: [
      'Higher posted limits, fewer junctions and longer distances to hospital are plausible mechanisms, and the file cannot separate them.',
      'The comparison is between casualties, not between risks, because no distance travelled is held.',
    ],
    conclusion:
      'Rural roads hold one casualty in six and more than half the deaths. The count is urban; the harm is not.',
  },
  '/charts/race-wins/': {
    background:
      'A UCI road result list ranks finishers, and a first place is the only win the file records. The share of riders who take one is a basic fact about the sport.',
    priorArt:
      'The same deposit backs the speed and career charts; its 3.3 million ranked placements had not been used for a win share.',
    gap: 'No table said how many riders win, and the deposit is the record, not every race.',
    problem: 'A reader cannot tell whether winning is rare, or whether the field simply grows.',
    aim: 'Measure the share of ranked riders with at least one win, by season and over the whole window.',
    objectives: [
      'Identify a rider as (fullname, country), the best key the deposit supports.',
      'Count distinct winners and distinct ranked riders in each season.',
      'Separate the shortened 2020 season from the trend.',
    ],
    hypothesis: 'The share is low and stable across full seasons.',
    axes: 'Horizontal: season. Vertical: share of ranked riders who won at least one race (%).',
    derivation:
      'Distinct rank-1 riders over distinct ranked riders per season, 2010–2020; a rider who wins twice counts once in each count; rider-wins.csv (DT-060).',
    limits:
      'Finishers only; no starters. A win outside the deposit is invisible. 2020 is a shortened calendar. Identity splits on a name variant and merges on a shared name.',
    results: [
      '7,534 of 51,861 ranked riders won at least once: 14.5%.',
      'The season share ran from 12.3% to 14.2% on full seasons.',
      '2020 falls to 10.2%, with 9,649 ranked riders against 15,344 in 2019.',
    ],
    discussion: [
      'The record grew by a third while the share of winners moved by about two points.',
      'The 2020 fall is a calendar effect, not a change in the sport.',
    ],
    conclusion: 'One ranked rider in seven won a race, and the share was stable across full seasons.',
  },
  '/charts/peloton-age/': {
    background:
      'The age column is the only age field in the deposit, and it is not a season field. Reading it as one invents a trend.',
    priorArt: 'The career table (DT-011) gives career spans; no table gave the age of the field on each start line.',
    gap: 'A naive read of the age column makes the 2010 field look eleven years older than it was.',
    problem: 'Is the UCI road field getting older?',
    aim: 'Measure season age after correcting the column, and draw the middle half of the field.',
    objectives: [
      'Establish the reference year of the age column by checking riders across seasons.',
      'Compute season age and the median and quartiles per season.',
      'Report the age coverage and the excluded rows.',
    ],
    hypothesis: 'The median moves by no more than one year across the window.',
    axes: 'Horizontal: season. Vertical: age in the season (years). The band is p25 to p75.',
    derivation:
      'season age = column age − (2021 − season), because the column is age at the 2021-10-08 extraction and is constant for a rider; median and p25/p75 over ranked finishes; peloton-age.csv (DT-061).',
    limits:
      'Finish-weighted, not rider-weighted. Category mix not held constant. Finishers only. Age is not checked against a birth date.',
    results: [
      'The median was 25 from 2010 to 2016, 24 in 2017–2019 and 25 in 2020.',
      'The middle half moved from 22–29 to 21–28 and back to 22–29.',
      '3,332,678 ranked finishes carry a usable age; 2,685 are excluded.',
    ],
    discussion: [
      'The correction is the finding: the raw column falls eleven years across the window because every row carries the same extraction date.',
      'A finish-weighted median follows the calendar mix, not the average contract.',
    ],
    conclusion: 'The peloton did not get older. Its median stayed at 24 or 25 years.',
  },
  '/charts/early-win/': {
    background:
      'Career length in this record is the seasons a rider appears between 2010 and 2020. A win is a marker a team and a race both see.',
    priorArt: 'DT-011 and DT-008 hold careers and seasons but not the age at a first win.',
    gap: 'Winners and non-winners were never compared on the same window.',
    problem: 'Does an early win predict a longer career?',
    aim: 'Compare seasons seen by age at first win, and say what the window can and cannot support.',
    objectives: [
      'Set each rider’s first rank-1 season and correct its age to the season.',
      'Group riders by first-win age and join DT-011 career length.',
      'Report median, quartiles and the share seen for five seasons or more.',
    ],
    hypothesis: 'Winners are seen longer, and the age split is largely mechanical.',
    axes: 'Horizontal: seasons seen in the record (years). Vertical: group by age at first win.',
    derivation:
      'First rank-1 season age joined to DT-011 duration_years; median with p25–p75; early-win.csv (DT-062).',
    limits:
      'Left truncation at 2010 and right censoring at 2020. Late winners must already have been present. The never-won group holds many one-day entrants. No causal claim.',
    results: [
      'Won at 23 or younger: 4,757 riders, median 5 seasons; 58.9% lasted five or more.',
      'Won at 24 or older: 2,759 riders, median 7 seasons; 72.7% lasted five or more.',
      'Never won: 44,327 riders, median 1 season; 11.8% lasted five or more.',
    ],
    discussion: [
      'A winner is a rider a race invites and a team keeps; the record sees both sides of that.',
      'The late-winner group looks longer partly because a first win at 24 proves the rider was already there.',
    ],
    conclusion: 'A win marks a longer career; it does not cause one.',
  },
  '/charts/wins-by-nation/': {
    background:
      'The UCI road calendar is the only complete record of who won which race, and it carries the winner’s country for almost every race-year.',
    priorArt: 'The deposit gives 9,749 road race-years 2010–2020, already used for coverage and career work.',
    gap: 'The deposit has no starter list and no stage field, so it can count wins but not win rates, and a grand tour counts once.',
    problem: 'A simple count of wins by country is read as national strength when it is partly a map of where races are staged.',
    aim: 'Count road race-years by the winner’s country, name the leaders and state what the count cannot support.',
    objectives: [
      'Group every race-year by winner_country and exclude the rows without one.',
      'Draw the top twelve and pool the rest into one bar.',
      'State that the count follows the calendar, not a nation’s strength.',
    ],
    hypothesis: 'A small group of cycling nations will take most race-years, and the tail will be long and thin.',
    axes: 'Category axis: country of the winner. Value axis: race-years won (count).',
    derivation:
      'Every road race-year in DT-007 grouped by winner_country; four rows without a country excluded; top twelve drawn and 107 pooled; wins-by-nation.csv (DT-063).',
    limits: 'No starters, no stage split, uneven calendar density by country, 2010–2020 only.',
    results: [
      'Italy leads with 829 race-years (8.5%), then the Netherlands with 800 and France with 614.',
      'The top twelve countries take 5,162 race-years, 53.0%.',
      '119 countries appear at least once.',
    ],
    discussion: [
      'Italy, the Netherlands, France and Belgium host much of the classic calendar, so part of the lead is opportunity.',
      'Without a starter count the page cannot give a win rate.',
    ],
    conclusion: 'Italy and the Netherlands take one road win in six, but the figure measures the calendar as much as the riders.',
  },
  '/charts/race-days/': {
    background:
      'A professional season is a calendar of one-day races and stage races, and its size is a basic fact about the sport.',
    priorArt: 'The 2017–2023 race corpus holds 8,094 editions, each flagged as a stage race or a one-day race.',
    gap: 'The corpus has no stage count and no date, so race days cannot be counted; the work list asked for days, and only editions are held.',
    problem: '“Race days” and “race editions” are used as if they were the same, and a three-week tour disappears into a single count.',
    aim: 'Count editions per season by class, and state the day-count limit on the page.',
    objectives: [
      'Count every corpus row once by season and split on is_stage.',
      'Draw the season totals and the two classes.',
      'Name the uneven coverage and the COVID season.',
    ],
    hypothesis: 'Stage races will be the clear majority of editions in every season.',
    axes: 'Horizontal: season. Vertical: race editions in the corpus (count), split into one-day and stage races.',
    derivation: 'Every corpus row counted once by season and split on is_stage; race-days.csv (DT-064).',
    limits: 'Editions, not days. Uneven coverage, thin in 2017. 2020 is a COVID season. No starters or distances used.',
    results: [
      '5,594 of 8,094 editions are stage races, 69.1%.',
      'Season totals run from 624 in 2020 to 1,623 in 2019.',
      '2017 lists 728 editions against 1,481 in 2018, which is coverage rather than growth.',
    ],
    discussion: [
      'A count of editions understates the calendar, because stage races hold many more days than one-day races.',
      'Without a stage count the corpus cannot say how many days a season holds.',
    ],
    conclusion: 'Two in three editions are stage races, and the chart stops short of race days by necessity.',
  },
  '/charts/kit-supplier-country/': {
    background:
      'The peloton is a shop window for clothing brands. Where those brands come from is a fact about the sport’s supply chain.',
    priorArt: 'The Kit Index records a clothing supplier for 40 of the 44 teams in the 2026 season, and a country for every brand.',
    gap: 'No table joined the peloton’s suppliers to their countries, and a team’s country is not its supplier’s country.',
    problem: 'A supplier list is usually read as a national industry, when it is a list of who the teams wear.',
    aim: 'Count the 2026 peloton’s clothing suppliers by the country of the brand.',
    objectives: [
      'Join each supplier to the country in the brand register.',
      'Count suppliers and teams per country; count a supplier once.',
      'State the four teams with no recorded supplier and the single-season limit.',
    ],
    hypothesis: 'One country will hold a large share of the suppliers, and most countries will hold one.',
    axes: 'Category axis: country of the supplier brand. Value axis: clothing suppliers in the 2026 peloton (count).',
    derivation:
      'Every team-supplier pair in the Kit Index 2026 table, joined to the brand country; a supplier counts once per country; kit-supplier-country.csv (DT-065).',
    limits:
      'One season. A supplier count, not a market share. A brand’s home is not always where kit is made. Four teams with no supplier are excluded.',
    results: [
      'Italy holds 8 of the 24 suppliers (33.3%) and dresses 13 teams.',
      'France holds 3 suppliers and 4 teams; Spain 2 and 4; the USA 2 and 3.',
      'Ten of the twelve countries hold one supplier each.',
    ],
    discussion: [
      'The Italian cluster is several brands, not one firm.',
      'A list this short describes who the teams wear, not the size of a national industry.',
    ],
    conclusion: 'One kit supplier in three is Italian, and the rest of the peloton’s supply is a long tail of single brands.',
  },
  '/charts/speed/': {
    background:
      'Winning speed is the simplest summary of a Tour de France: the as-ran distance divided by the winner’s time. It folds route, weather, field and tactics into one number.',
    priorArt:
      'The Tour’s edition articles publish distance and time for every year, and the 2010 peer-reviewed study by El Helou and colleagues used the same arithmetic to describe a speed plateau.',
    gap:
      'Most public speed claims mix total distance with stage distance, or compare eras without saying that the race distance changed. The two axes are usually drawn apart, so the trade-off is invisible.',
    problem:
      'A rise in winning speed could come from fitter riders or from a shorter, easier route. The chart has to show both at once.',
    aim:
      'Measure winning speed and route length for every Tour edition, and separate the distance effect from the time trend.',
    objectives: [
      'Compute speed as distance over time for all 98 editions, with no imputation.',
      'Draw the distance small multiple beside the speed series.',
      'Fit an ordinary least-squares line on 1990–2026 and state the residual spread.',
    ],
    hypothesis:
      'If route length drives the trend, speed and distance should move together. If training and equipment drive it, speed should rise while distance stays flat or falls.',
    axes: 'Vertical: winning speed in km/h. Horizontal: edition year. The small multiple below uses route length in km.',
    derivation:
      'Distance and time are read from the edition infobox. Speed is distance ÷ time, converted to km/h. The trend line is OLS on editions from 1990, the period with complete times.',
    limits:
      'The race distance is the as-ran total, which includes prologues and team time trials. Weather and route profile are not held, so the residual is not a clean measure of difficulty.',
    results: [
      'The fastest edition is 2026 at 43.89 km/h; the slowest is 1924 at 23.97 km/h.',
      'Route length has fallen since the 1920s while speed has risen, so the two series move in opposite directions.',
      'The post-1990 fit is positive, but the spread around it is wide enough that one edition proves little.',
    ],
    discussion: [
      'The distance series is the control. Without it, the speed rise looks like a pure performance story.',
      'The chart cannot separate equipment, nutrition, field depth and route design. It can only show that distance is not the explanation.',
    ],
    conclusion:
      'Winning speed has risen while the race has become shorter. The chart supports a performance reading, not a route-only one.',
  },
  '/charts/age/': {
    background:
      'The age of a Tour winner is a selection outcome: it shows when the race is won, not when a rider peaks. A flat median across a century of change is therefore a real finding.',
    priorArt:
      'Birth dates are held in Wikidata and the winners list is on Wikipedia. Age-at-win is standard in sports history, but it is usually reported as a mean over a short window.',
    gap:
      'A mean hides the spread, and a short window hides the century. The youngest and oldest winners are named in prose but rarely drawn against the whole series.',
    problem:
      'Equipment, training and talent identification all changed. If any of them changed the age at which a rider can win, the median should move.',
    aim:
      'Draw winner age for all 98 editions and test whether the centre or the spread has moved.',
    objectives: [
      'Compute age at 1 July of the race year from date of birth.',
      'Draw a rolling median over ±4 years and the mean line.',
      'Name the youngest and oldest winners and their editions.',
    ],
    hypothesis:
      'If the sport selects for maturity, the median age stays near 28 even when training and equipment change.',
    axes: 'Vertical: winner age in years. Horizontal: edition year. Dots are editions; the line is a rolling median.',
    derivation:
      'Age = race year minus birth year, adjusted for a birthday after 1 July. Mean is the arithmetic mean; the median line uses a window of ±4 editions.',
    limits:
      'Winners only. The chart says nothing about the age of the field, and a rider who never wins is absent.',
    results: [
      'The mean winner age is 27.66 years and the median is 28.',
      'The youngest winner is 19 and the oldest is 36.',
      'The rolling median stays within about two years of 28 across the century.',
    ],
    discussion: [
      'A stable centre with a stable spread is consistent with selection for maturity.',
      'The recent run of young winners is a handful of editions, not yet a trend.',
    ],
    conclusion:
      'The age at which the Tour is won has barely moved since 1903, while almost everything around it has.',
  },
  '/charts/winners/': {
    background:
      'A Tour career is short for most riders but long for a few. The gap between first and last title measures how long the same rider can return to the top.',
    priorArt:
      'Winners lists give first and last win years directly. Career-length studies usually use full results, which are not held before 2010.',
    gap:
      'The repeat winners are named, but the span is rarely drawn. A count of wins hides whether they came in one run or across a decade.',
    problem:
      'A high repeat share could mean dominance or a small field. The span shows which reading fits.',
    aim: 'Measure the winning span for every rider who won more than once and the share of editions they hold.',
    objectives: [
      'Group editions by winner and take last year minus first year.',
      'Report the repeat share of all editions.',
      'Draw each winner’s span as a line from first to last title.',
    ],
    hypothesis:
      'If dominance is concentrated, a small number of riders should hold a large share of editions across long spans.',
    axes: 'Vertical: rider, ordered by first title. Horizontal: year. Each line runs from first win to last win; dots mark titles.',
    derivation:
      'Winners are grouped by cleaned rider name. A span of zero is a single title. The repeat share is editions won by repeat winners divided by all editions.',
    limits:
      'Name cleaning can merge or split riders. The chart covers winners only, so a rider with many placings and no title is absent.',
    results: [
      'Most winners hold one title; a small group holds several.',
      'The longest spans run across a decade or more.',
      'The repeat share is high enough that the record is not a sequence of one-off winners.',
    ],
    discussion: [
      'Long spans are consistent with a small group of riders who can peak repeatedly.',
      'The chart cannot separate dominance from a thin field without the full results.',
    ],
    conclusion:
      'The Tour has been won repeatedly by a small group, and their spans are long.',
  },
  '/charts/kit-deals/': {
    background:
      'A clothing supplier deal is a contract with a start and, often, no recorded end. Treating open deals as zero-length would bias every average downward.',
    priorArt:
      'The Kit Index records supplier spans. Survival analysis is the standard tool for right-censored durations and is used in medicine and economics.',
    gap:
      'Public kit histories list suppliers by season but rarely estimate how long a deal lasts. Simple averages drop the deals that are still running.',
    problem:
      'The mean deal length is unknown because many deals have not ended. A method is needed that uses the open deals without inventing an end date.',
    aim: 'Estimate the survival curve of kit deals and report the median with its uncertainty.',
    objectives: [
      'Build a start and end year for every recorded contract.',
      'Right-censor open contracts at 2026.',
      'Draw a Kaplan–Meier curve with a Greenwood 95% band.',
    ],
    hypothesis:
      'If kit deals are sticky, the survival curve should stay above 50% for several years, and the median should sit near three years.',
    axes: 'Vertical: share of deals still running, 0–100%. Horizontal: years since the deal started.',
    derivation:
      'Each contract contributes from its start year to its end year or to 2026. Kaplan–Meier multiplies the one-minus-hazard at each event time; the Greenwood formula gives the band.',
    limits:
      '102 contracts from one index. A supplier that is unrecorded is not a deal that ended, so the curve is an estimate for the recorded set.',
    results: [
      'The median recorded deal lasts about three years.',
      '37 of 102 contracts are still open at the cut-off.',
      'The 95% band widens after the median, where few deals remain at risk.',
    ],
    discussion: [
      'Censoring is the point: the open deals carry information about survival, not about failure.',
      'The record covers teams in the Kit Index, not the whole peloton.',
    ],
    conclusion:
      'Recorded kit deals have a median of about three years; the open contracts make that a survival estimate, not a simple average.',
  },
  '/charts/kit-colours/': {
    background:
      'A team’s jersey colour is a brand asset. The Kit Index records a dominant colour per team-season, which makes colour history a dated, countable series.',
    priorArt:
      'The Kit Index publishes colour spans. Earlier versions of this chart drew six colour names as lines, then the field as a composition.',
    gap:
      'A single stacked column per season hides the team. A team-level trace is needed to see whether a colour change belongs to a team or to the field.',
    problem:
      'Two questions share one table: what share each colour family holds in a season, and how one team’s colour changes over time. The page must answer both without pretending they are the same measure.',
    aim:
      'Draw the field by season, one square per team, and one row per team across the years, on stated scales.',
    objectives: [
      'Expand each colour span to one row per team-season.',
      'Fold the index’s colour names into its 12 published families.',
      'Draw men and women on equal panels with a shared 0–100% scale.',
      'Give every colour family its own panel on one shared vertical scale.',
    ],
    hypothesis:
      'If colour is a brand asset, most teams should hold one family for several seasons, and changes should cluster at supplier or title-sponsor changes.',
    axes: 'Vertical: share of recorded teams in that season, 0–100%, on every panel. Horizontal: season, 2010–2026.',
    derivation:
      'A family’s share is its teams divided by the teams recorded that season. Empty seasons are absent, not zero. The waffle draws one square per recorded team; outlined squares are editorial spans.',
    limits:
      'Coverage is small and uneven: 7 men’s teams in 2010 and 13 in 2026, 2 to 9 women’s teams. A small field makes a large share.',
    results: [
      'Blue is the most-held family, at 30% of team-seasons at its peak.',
      'Most teams keep one family for as long as the record covers them; a minority change once or more.',
      'Men’s and women’s records start in different years, and the empty early women’s years are absence.',
    ],
    discussion: [
      'The team trace is the stronger evidence: it shows a decision, not just a season share.',
      'The small and uneven field means the leading family can change with a handful of teams.',
    ],
    conclusion:
      'Blue leads the recorded peloton, but the durable finding is at team level: most teams hold one colour family across their recorded seasons.',
  },

  '/charts/speed-era/': {
    background:
      'A published statistical study found a level shift in Tour winning speed after 1993. A review of the race should test that claim against the winners as they stand today.',
    priorArt:
      'El Helou et al. (2010) fitted asymptotic mean speeds for periods of the Tour and reported a shift to about 40.26 km/h in period 4, after 1993.',
    gap:
      'The study ends before the last decade of editions, and the Tour’s own winners are rarely plotted against its period means.',
    problem:
      'A published plateau can be checked, but only if the same arithmetic is applied to the current winners list and the periods are labelled.',
    aim:
      'Redraw the Tour winner speeds against the published period means and see where the editions since 2008 sit.',
    objectives: [
      'Recompute winner speed from distance and time for every edition.',
      'Draw the published period-3 and period-4 means as era segments.',
      'Report the median of editions after 2008 and compare it with the published plateau.',
    ],
    hypothesis:
      'If the level shift is real, the editions after 2008 should sit at or above the published 40.26 km/h mean more often than not.',
    axes: 'Vertical: winning speed in km/h. Horizontal: edition year. Horizontal bars mark the published era means.',
    derivation:
      'Winner speed is distance ÷ time from the winners table. The era lines are copied from the cited study, not refitted. Medians are taken over the stated year windows.',
    limits:
      'The reproduced speed depends on the as-ran distance in the winners table. The study used its own cleaning rule, so the two series are comparable but not identical.',
    results: [
      'The median Tour speed from 2009 to 2026 is 40.56 km/h.',
      'Most editions since 2008 sit above the published 40.26 km/h plateau.',
      'The pre-1993 editions sit below it, as the study reported.',
    ],
    discussion: [
      'A published finding that survives a new set of editions is stronger than one that is only cited.',
      'Agreement does not explain the shift. Equipment, nutrition and route design remain candidates.',
    ],
    conclusion:
      'The published level shift holds for the editions since 2008: the Tour has run above the 40.26 km/h plateau.',
  },

  '/charts/home-wins/': {
    background:
      'A home win is a race won by a rider from the country that hosts it. It is a simple way to ask whether local knowledge, travel and selection matter.',
    priorArt:
      'UCI race-years from 2010 to 2020 carry the winner and the race location. National championships are usually excluded because every winner is local by construction.',
    gap:
      'Home advantage is often discussed from a handful of races. A full race-year table allows a rate by class, with intervals.',
    problem:
      'A single home-win percentage hides the difference between a national calendar race and a WorldTour one-day.',
    aim: 'Measure the home-win rate by UCI class and test whether class predicts it.',
    objectives: [
      'Match the winner’s country to the race location for every race-year.',
      'Exclude national championships.',
      'Report Wilson 95% intervals for each class.',
      'Fit and test a logistic model on class, sex, category and year.',
    ],
    hypothesis:
      'If travel and local knowledge matter, the home-win rate should fall as the class rises and the field becomes more international.',
    axes: 'Vertical: share of race-years won by a host-country rider, 0–100%. Horizontal: UCI class. Whiskers are Wilson 95% intervals.',
    derivation:
      'A race-year is a home win when the winner’s country equals the race location. Intervals are Wilson score intervals. The model is trained on 2010–2017 and tested on 2018–2020.',
    limits:
      'Race location is a country, not a region. A rider who lives near the border is not counted as local. The test period is three seasons.',
    results: [
      '34% of 6,925 race-years went to a host-country rider.',
      'The rate is 51% at Class 1 one-days and 17% at WorldTour one-days.',
      'The logistic model beats the null on the test years: Brier 0.2004 against 0.2116.',
    ],
    discussion: [
      'The class gradient is the finding; the overall rate mixes very different races.',
      'A country-level location cannot separate a local rider from a neighbour who crosses a border.',
    ],
    conclusion:
      'Home wins are common in lower classes and rare at WorldTour one-days, and class carries real predictive signal.',
  },

  '/charts/rider-survival/': {
    background:
      'Most professional road riders have short careers, but the record only shows riders who appear in results. A career that is still running is not a career that has ended.',
    priorArt:
      'The UCI results deposit for 2010–2020 gives 3.3 million results and 51,861 riders, identified by name and country.',
    gap:
      'A mean career length over a fixed window counts active riders as if they had retired at the window’s end.',
    problem:
      'Careers are right-censored at 2020. A survival curve is needed to use the active riders without inventing a retirement date.',
    aim: 'Estimate the observed career-length distribution with right censoring at 2020.',
    objectives: [
      'Build one career row per (name, country) identity.',
      'Right-censor riders active in 2020.',
      'Draw a Kaplan–Meier curve with a Greenwood 95% band.',
    ],
    hypothesis:
      'If the field turns over quickly, the survival curve should fall below 50% within a few seasons.',
    axes: 'Vertical: share of riders still observed, 0–100%. Horizontal: seasons observed, 0–11.',
    derivation:
      'Career length is the number of seasons between first and last result in the window. Kaplan–Meier handles the riders still active at 2020; the band is Greenwood.',
    limits:
      'The window is 2010–2020, so a career that began earlier is left-truncated. Name and country is a proxy identity and can merge two riders.',
    results: [
      'The median observed career is two seasons.',
      '9,600 riders are still active at the cut-off and are censored, not counted as retired.',
      'The curve is steep in the first two seasons and flattens after that.',
    ],
    discussion: [
      'A two-season median describes the observed record, not every licensed rider.',
      'Left truncation means long careers that started before 2010 are undercounted.',
    ],
    conclusion:
      'In the 2010–2020 record, half of riders appear for two seasons or fewer; censoring keeps the active riders from being read as retirements.',
  },

  '/charts/route-profiles/': {
    background:
      'Race routes are published as GPX traces. The shape of the elevation profile is a better description of difficulty than a single climb total.',
    priorArt:
      'The route census holds 8,092 GPX files. An earlier table (DT-012) measured distance and ascent; this chart resamples the profiles to compare shapes.',
    gap:
      'A total ascent cannot show where the climbing sits. A route with one long climb and a route with many rollers can share a total.',
    problem:
      'Profiles have different lengths and point densities. They must be resampled before they can be drawn together.',
    aim: 'Draw the elevation profile of a deterministic sample of routes and compare their climbing per 100 km.',
    objectives: [
      'Take every 40th route from the census, giving 203 routes.',
      'Resample each profile to 101 points and smooth over five points.',
      'Draw median and 10–90th percentile bands.',
      'Cross-check ascent against the census total.',
    ],
    hypothesis:
      'If the sample is representative, its median climbing per 100 km should sit near the census median.',
    axes: 'Vertical: elevation in metres above sea level. Horizontal: share of route distance, 0–100%.',
    derivation:
      'Each GPX trace is resampled along distance to 101 points. Ascent sums positive changes after smoothing. The sample is every 40th file, fixed before drawing.',
    limits:
      'GPX elevations can be barometric or DEM-derived, and the source differs by file. The sample is deterministic, not random.',
    results: [
      'The median sampled route climbs 1,036 m per 100 km.',
      'The flattest tenth climbs under 300 m per 100 km; one route in five climbs more than 1,500 m.',
      'The census cross-check disagrees by a median of 1.86%.',
    ],
    discussion: [
      'The bands show that the median hides a wide range of route shapes.',
      'One long climb and many rollers can share a total, so the profile shape is the useful part.',
    ],
    conclusion:
      'Sampled race routes climb about a kilometre per 100 km at the median, with a long tail of much hillier routes.',
  },

  '/charts/route-steepest/': {
    background:
      'Average gradient hides the hardest kilometre. A race can be decided on one steep pitch that a route-wide mean barely registers.',
    priorArt:
      'The gradient census measures every 1 km window on 8,080 routes, including the steepest 1 km and 5 km.',
    gap:
      'Route-level ascent is published widely; the steepest kilometre is not, because it needs the full trace.',
    problem:
      'The steepest kilometre depends on how elevation is smoothed and how windows are aligned.',
    aim: 'Measure the steepest 1 km window on the sampled routes and describe its distribution.',
    objectives: [
      'Smooth each trace over five points.',
      'Slide a 1 km window and take the maximum positive gradient.',
      'Draw the distribution in one-percentage-point bins.',
    ],
    hypothesis:
      'If race routes are designed around difficulty, the steepest kilometre should sit well above the route mean gradient.',
    axes: 'Vertical: number of routes. Horizontal: steepest 1 km gradient in percent.',
    derivation:
      'Each route is resampled by distance. A 1 km window moves along the trace; the steepest positive rise is kept. Descents are ignored.',
    limits:
      'Smoothing can lower a very short ramp. A 1 km window is a choice, not a natural unit.',
    results: [
      'The median route’s steepest kilometre is 7.14%.',
      'The 90th percentile is 11.14%, and the maximum is 17.6%.',
      'The distribution is right-skewed: most routes sit between 4% and 9%.',
    ],
    discussion: [
      'The steepest kilometre is a better difficulty marker than mean gradient for one-day races.',
      'A different window length would move the tail, which is why the choice is stated.',
    ],
    conclusion:
      'The median sampled route has a kilometre at 7.1%, and one route in ten has a kilometre above 11.1%.',
  },

  '/charts/route-uphill/': {
    background:
      'A route total can hide where the climbing sits. The share of distance at 4% or steeper is a simple measure of how much of a race is actually uphill.',
    priorArt:
      'The gradient census measures every 250 m window on 8,080 usable GPX traces from the 2017–2023 deposit.',
    gap:
      'Race previews describe climbs, but a route-wide share at a fixed threshold is rarely published from the full trace.',
    problem:
      'The share depends on the threshold and on smoothing. A 4% cut is a choice, not a natural boundary.',
    aim: 'Measure the share of each route at 4% or steeper and describe how that share is distributed across the census.',
    objectives: [
      'Smooth each GPX trace over five points.',
      'Move a 250 m window along the trace and mark the distance at or above 4%.',
      'Divide that distance by the route length and draw the distribution.',
    ],
    hypothesis:
      'If most race routes are designed around a few decisive climbs, the median share should be small and the tail should hold a separate group of hill climbs and time trials.',
    axes: 'Vertical: number of routes. Horizontal: share of route distance at 4% or steeper, in 5-point bins with 50%+ grouped.',
    derivation:
      'For every route, elevation is smoothed over five points and a 250 m window is moved along the trace. The share is the distance whose window is at or above 4%, divided by the route length. Routes shorter than 1 km are excluded.',
    limits:
      'The elevation is a DEM estimate, not a survey. The 4% threshold is a choice, and the deposit covers 2017–2023 only. Short hill climbs and time trials dominate the 50%+ bin.',
    results: [
      'The median route spends 7.66% of its distance at 4% or steeper.',
      'The 90th percentile is 21.87%, and 1,189 routes have no 4% section at all.',
      '1,041 routes spend at least a fifth of their distance at 4% or steeper; the steepest is a 9.8 km stage at 99.45%.',
    ],
    discussion: [
      'A small median share is compatible with a race decided on one climb: the climb is a small part of the distance and a large part of the selection.',
      'The tail is not a scale of difficulty on its own. Short hill climbs and time trials sit there because almost their whole route is uphill.',
    ],
    conclusion:
      'Most race routes are mostly flat, but a substantial minority are almost entirely uphill. The share separates the two kinds of race.',
  },

  '/charts/course-speed/': {
    background:
      'A longer race need not be slower. Distance adds hours but also more flat road, while climbing adds effort that a distance total hides.',
    priorArt:
      'The pro race corpus holds 5,791 editions with a winner time and a GPX route, which allows distance and climbing to be tested together.',
    gap:
      'Race previews discuss length and difficulty separately. A joint split by distance and climbing is rarely drawn from one table.',
    problem:
      'Distance and climbing are correlated. A simple distance comparison can attribute the effect of hills to length.',
    aim: 'Estimate winning speed from distance and climbing per kilometre, with both held in the same model.',
    objectives: [
      'Bin editions by distance and by climbing tercile.',
      'Report median winning speed in each cell.',
      'Fit speed on log distance and climbing per kilometre.',
      'State the exclusions and the R².',
    ],
    hypothesis:
      'If climbing is the real cost, speed should fall across climbing terciles and barely move across distance bands.',
    axes: 'Vertical: median winning speed in km/h. Horizontal: distance band; colours separate climbing terciles.',
    derivation:
      'Speed is distance ÷ winner time. Climbing terciles are cut at 8.04 and 13.42 m/km. The fit is speed ~ ln(distance) + climb per km.',
    limits:
      '1,812 editions have no time, 13 no ascent and 463 are under 40 km. Weather and field depth are not held.',
    results: [
      'Distance barely moves the median speed within a climbing tercile.',
      'Each extra 10 m/km of climbing costs about 3 km/h.',
      'The model explains 31.8% of the variance in speed.',
    ],
    discussion: [
      'The interaction is the point: length and climbing are not interchangeable measures of difficulty.',
      'A 32% fit leaves most variation to route, weather and tactics.',
    ],
    conclusion:
      'Climbing per kilometre predicts winning speed much better than race distance does.',
  },

  '/charts/grand-tours/': {
    background:
      'The Tour, Giro and Vuelta are the three three-week races. Comparing their winning speeds is a way to describe how each race has been run.',
    priorArt:
      'Wikipedia edition articles give distance and winning time for each race, and the winners table gives the Tour for 1903–2026.',
    gap:
      'The three races are usually compared by reputation. A common speed series across 285 editions is rare in one place.',
    problem:
      'The races differ in length, climbing and field. A speed gap can describe the races without ranking their difficulty.',
    aim: 'Draw winning speed for all three grand tours on one axis and compare era medians.',
    objectives: [
      'Compute speed as distance over time for every edition.',
      'Exclude the 1912 Giro, decided by team classification.',
      'Draw a ±5-year median line per race.',
      'Report medians for 1950–1979 and 2000–2026.',
    ],
    hypothesis:
      'If the Tour’s recent lead is a route effect, it should be small and should reverse in earlier eras.',
    axes: 'Vertical: winning speed in km/h. Horizontal: year. One line per race; dots are single editions.',
    derivation:
      'Speed = as-ran distance ÷ winner’s finishing time. The line is the median of editions within ±5 years, drawn only where at least three editions fall in the window.',
    limits:
      'Distances and times come from infoboxes and can be rounded. The races changed length and route philosophy, so the gap is not a difficulty score.',
    results: [
      'From 2000 to 2026 the Tour median is 40.55 km/h, the fastest of the three.',
      'In 1950–1979 both the Giro and the Vuelta were faster at the median than the Tour.',
      'The recent gap is about one kilometre per hour across three-week races.',
    ],
    discussion: [
      'The lead is recent, so it cannot be a fixed property of the Tour’s route.',
      'Length is not the explanation: the Tour and Giro medians are within 11 km of each other.',
    ],
    conclusion:
      'The Tour leads the other two grand tours now, but the order reverses in the mid-century decades.',
  },

  '/charts/gradient-speed/': {
    background:
      'Gradient is the share of vertical rise over distance, in metres per kilometre or percent. It is the most direct measure of how much work a route asks for.',
    priorArt:
      'The gradient census measures every GPX route from its own trace, and the pro race corpus supplies the winning time for 5,791 editions.',
    gap:
      'Race difficulty is often quoted from a published climb total, which mixes route length with steepness. The gradient from the trace is rarely joined to the result.',
    problem:
      'The relationship may be non-linear, and the editions are unevenly spread across the gradient range.',
    aim: 'Estimate the change in winning speed per metre per kilometre of measured climbing.',
    objectives: [
      'Join every edition to its own GPX gradient.',
      'Draw a density grid and binned medians.',
      'Fit a least-squares line and report the slope.',
    ],
    hypothesis:
      'If climbing is the main cost, the binned medians should fall monotonically as gradient rises.',
    axes: 'Vertical: winning speed in km/h. Horizontal: climbing in m per km. The line is a least-squares fit.',
    derivation:
      'Gradient = ascent ÷ distance on the route trace. The fit uses all 5,791 joined editions; no edition is imputed.',
    limits:
      'GPX ascent depends on smoothing and on the device. The join is exact on edition names, but a renamed edition would be dropped.',
    results: [
      'Each extra metre per kilometre of climbing costs about 0.36 km/h.',
      'The binned medians fall steadily across the gradient range.',
      'All 5,791 edition names joined exactly; none was imputed.',
    ],
    discussion: [
      'A 0.36 km/h cost per m/km is a description of the race record, not a physical law.',
      'The density grid shows where the editions actually sit, which the line alone hides.',
    ],
    conclusion:
      'Measured gradient is a strong, monotonic predictor of winning speed: about 0.36 km/h per m/km.',
  },

  '/charts/race-gradient/': {
    background:
      'Some races are hilly and some are flat, and the difference should show in the winning speed. One dot per race is a compact test of that idea.',
    priorArt:
      'The gradient census and the pro race corpus can be joined at race level, giving a median speed and a median gradient per race.',
    gap:
      'Grand-tour comparisons mix races with very different profiles. A race-level view keeps each race as one observation.',
    problem:
      'A race median hides the variation between its editions, and dot area can be misread as certainty.',
    aim: 'Draw median winning speed against median climbing for races with five or more editions.',
    objectives: [
      'Take races with at least five editions.',
      'Compute median speed and median m/km per race.',
      'Size each dot by the number of editions and label the axis.',
    ],
    hypothesis:
      'If gradient is the main cost, races with higher median climbing should sit lower on speed, across the whole set.',
    axes: 'Vertical: median winning speed in km/h. Horizontal: median climbing in m per km. Dot area is the number of editions.',
    derivation:
      'Each edition is joined to its route gradient. Race medians are taken over editions. Apostrophe variants of a race name are merged before grouping.',
    limits:
      'A race with five editions is noisier than one with fifty, and the dot area shows that but does not correct it.',
    results: [
      '337 races are drawn once each.',
      'The steepest race sits about 13 km/h below the flattest.',
      'That spread is larger than any decade of grand-tour change.',
    ],
    discussion: [
      'The race-level spread is the headline: profile matters more than era.',
      'The chart is descriptive. It does not control for field strength or distance.',
    ],
    conclusion:
      'Across races, a hillier profile goes with a slower winning speed, and the gap is large.',
  },

  '/charts/decade-speed/': {
    background:
      'A decade is a coarse but readable unit for a century of racing. Distributions show whether a fast decade is a shift or a few outliers.',
    priorArt:
      'The grand-tour table gives 285 editions, grouped into 36 race-decades with p10, p25, median, p75 and p90.',
    gap:
      'A single speed series hides the spread inside a decade. The 2020s in particular have few editions.',
    problem:
      'Decades have unequal numbers of editions, so a wide box can come from a small sample rather than a volatile era.',
    aim: 'Draw the distribution of winning speed per race and decade on one shared axis.',
    objectives: [
      'Group editions by race and decade.',
      'Interpolate the five percentiles from the sorted speeds.',
      'Draw one panel per grand tour with the edition count printed.',
    ],
    hypothesis:
      'If the recent rise is a real shift, the 2020s should sit above earlier decades on the median, not only in the tail.',
    axes: 'Vertical: winning speed in km/h, shared by all three panels. Horizontal: decade. Boxes run p25–p75; whiskers p10–p90.',
    derivation:
      'For each race-decade, speed is sorted and the five percentiles are linearly interpolated. Panels share one y-axis so heights can be compared.',
    limits:
      'The 2020s hold six or seven editions per race. A decade median from six races is a weak estimate.',
    results: [
      'The 2020s are the fastest decade of each grand tour.',
      'The Tour’s 2020s median is 41.82 km/h.',
      'The boxes widen in the early decades, where routes and fields varied more.',
    ],
    discussion: [
      'The shared axis is essential; separate axes would make a small gap look large.',
      'The thin 2020s sample is a reason to read the median, not the tail.',
    ],
    conclusion:
      'All three grand tours are at their fastest in the 2020s, on a small number of editions.',
  },

  '/charts/team-sponsors/': {
    background:
      'A cycling team is a stack of naming partners, not one brand. Counting sponsor statements per team-season shows whether that stack has grown.',
    priorArt:
      'Wikidata records sponsor statements (P859) on team items, with start (P580) and end (P582) qualifiers, under CC0.',
    gap:
      'Team names change every few years, and the number of partners is rarely counted across seasons. The record is the only open series of dated statements.',
    problem:
      'An open-ended statement has no end year. Treating it as absent would undercount the current teams.',
    aim: 'Estimate the mean and median sponsors per team-season from dated statements, with open ends counted.',
    objectives: [
      'Place each statement in every season it covers.',
      'Count open-ended statements as active through 2026.',
      'Print the number of teams held for each season.',
    ],
    hypothesis:
      'If the sponsor stack has grown, the mean should rise while the median stays low, because most teams still carry one or two names.',
    axes: 'Vertical: sponsors per team. Horizontal: season, 2010–2026. Mean and median are drawn separately.',
    derivation:
      'A sponsor is active when start ≤ season and end is empty or ≥ season. Mean and median are per team-season. 91 statements with no start date are excluded, not placed.',
    limits:
      'The record is Wikidata, not the UCI entry list. A sponsor that is not stated is not a sponsor that does not exist.',
    results: [
      'The mean rises from 1.1 to 1.7 sponsors per team between 2010 and 2026.',
      'The median stays at one across the series.',
      '76 of 122 statements are open-ended.',
    ],
    discussion: [
      'The mean and median tell different stories: a few teams carry many names, most carry one.',
      'Part of the rise is the record filling in, which is why the team count is printed per season.',
    ],
    conclusion:
      'The mean sponsor count has risen while the median has not, so the growth is in the tail of multi-sponsor teams.',
  },

  '/charts/sponsor-churn/': {
    background:
      'Sponsors join and leave. Arrivals are dated by a start year; departures only exist when an end year was recorded.',
    priorArt:
      'The same Wikidata statements used for the sponsor count carry both qualifiers, so churn can be counted from the same rows.',
    gap:
      'A churn rate usually treats every statement as ended. In an open record, the open statements are the majority and must not be counted as departures.',
    problem:
      'Counting arrivals and departures from the same table can make the leaving bar look small for a reason that is not the sport.',
    aim: 'Count dated arrivals and recorded departures by season and state the open-ended share.',
    objectives: [
      'Count arrivals by start year.',
      'Count departures by recorded end year.',
      'Print the number of statements still open.',
    ],
    hypothesis:
      'If churn is low, recorded departures should be fewer than arrivals in most seasons, and many statements should remain open.',
    axes: 'Vertical: number of sponsor statements. Horizontal: season. Arrivals and departures are separate bars.',
    derivation:
      'Arrivals are start years; departures are end years. An open statement has no departure. Bars count statements, not teams.',
    limits:
      'A missing end year is not evidence that a sponsor stayed. The leaving bar is a floor on departures.',
    results: [
      '76 of 122 statements are still open.',
      'Recorded departures are fewer than arrivals in most seasons.',
      'Seasons with neither an arrival nor a departure are absent from the chart.',
    ],
    discussion: [
      'The open statements are the reason the leaving bar is a floor.',
      'A parent group and its brand are two statements, so the count is not a count of companies.',
    ],
    conclusion:
      'Recorded departures are rarer than arrivals, but the open statements mean the leaving side is a lower bound.',
  },

  '/charts/brand-origins/': {
    background:
      'The country on a kit brand is the address on the label, not necessarily the address of the factory. It still describes where the kit industry is registered.',
    priorArt:
      'The Kit Index brand table holds 298 brands with country, founding year, owner group and team-seasons supplied.',
    gap:
      'Brand lists are usually ranked by size or fame. A country count shows the concentration of the recorded industry.',
    problem:
      '297 of 298 brands carry a country, so one brand is unplaced. The chart must say so rather than drop it silently.',
    aim: 'Count recorded kit brands by country and state the unplaced remainder.',
    objectives: [
      'Count brands per country.',
      'Plot the top 15 and group the rest.',
      'Print the number of brands with no country.',
    ],
    hypothesis:
      'If kit registration follows the sport’s European history, Italy, France and Belgium should appear high, with a strong US and UK presence.',
    axes: 'Vertical: country, ordered by brand count. Horizontal: number of brands.',
    derivation:
      'Country counts are taken directly from the brand table. The top 15 are drawn; the remainder is grouped and labelled.',
    limits:
      'A brand can be registered in one country and made in another. The count is an address book, not a production map.',
    results: [
      'The USA has the most brands, at 54.',
      'The USA, the UK and Italy together hold 43% of the brands.',
      '297 of 298 brands carry a country.',
    ],
    discussion: [
      'The count describes the Kit Index, which is built around teams and their suppliers.',
      'Registration country is a weak proxy for manufacturing or ownership.',
    ],
    conclusion:
      'Recorded kit brands cluster in the USA, the UK and Italy, with one brand unplaced.',
  },

  '/charts/brand-age/': {
    background:
      'A founding year is a rare, hard fact in a brand list. The absence of one is also a fact, and it outnumbers the presence here.',
    priorArt:
      'The Kit Index brand table records a founding year where one is published, alongside country and owner group.',
    gap:
      'A histogram of brand ages usually drops the undated brands, which makes the industry look older than the record supports.',
    problem:
      'Only 57 of 298 brands are dated, 17 of them through a Wikidata match. Any age distribution must show the 241 undated brands beside it.',
    aim: 'Draw the age distribution of the dated brands and state the undated majority.',
    objectives: [
      'Take founding year where recorded.',
      'Match undated brands to Wikidata inception statements on an exact name.',
      'Bin dated brands by decade of founding, split by source.',
      'Print the dated and undated counts.',
    ],
    hypothesis:
      'If the kit industry consolidated in the late twentieth century, the dated brands should cluster in the 1970s to 1990s.',
    axes: 'Vertical: number of brands. Horizontal: decade of founding. Undated brands are counted in a separate stated total, not placed in a bin.',
    derivation:
      'Age = 2026 minus founding year. Only brands with a year are binned. The Kit Index year is used first; the Wikidata match fills 17 more, accepted only on an exact English label, a business description and an agreeing country. The undated remainder is reported in the caption and the values list.',
    limits:
      '57 brands is a small and selected set: a brand with a well-kept history is more likely to be dated. A Wikidata year is that item\u2019s claim, not a company register, and name variants were not accepted.',
    results: [
      '57 of 298 brands carry a founding year: 40 from the Kit Index and 17 from Wikidata.',
      'Castelli is the oldest dated brand, founded in 1876.',
      '208 of the brands searched had no Wikidata item with the exact name and a founding date.',
    ],
    discussion: [
      'The 241 undated brands are still the finding. A chart of the 57 would misrepresent the index.',
      'Selection bias runs toward old, well-documented brands. Dating the rest needs company registers, not another exact-name pass.',
    ],
    conclusion:
      'Most kit brands cannot be dated from this record, and the 57 that can are not a representative sample.',
  },

  '/charts/brand-ownership/': {
    background:
      'Many kit brands sit inside larger groups. The owner table records those links where they are published, and leaves the rest blank.',
    priorArt:
      'The Kit Index owner table maps 24 brands to 18 groups; the brand table records which brand belongs to which group.',
    gap:
      'A list of groups hides how concentrated ownership is. A count per group shows the shape without a market-share claim.',
    problem:
      '274 brands carry no recorded group. They cannot be treated as independent; their ownership is simply unrecorded.',
    aim: 'Count brands per owner group and state the unrecorded remainder.',
    objectives: [
      'Group brands by recorded owner.',
      'Count brands per group.',
      'Print the number of brands with no group.',
    ],
    hypothesis:
      'If the kit market is consolidated, a small number of groups should hold several brands each.',
    axes: 'Vertical: owner group. Horizontal: number of recorded brands in the group.',
    derivation:
      'The count is a join from brand to owner group in the Kit Index owner table. No group is inferred from a brand name.',
    limits:
      'Only recorded links are counted. The 274 unrecorded brands are not independents, and a group can own brands outside the index.',
    results: [
      '24 brands sit in 18 recorded groups.',
      'MVC Group holds four of them, the largest count.',
      '274 of 298 brands carry no recorded parent.',
    ],
    discussion: [
      'The recorded groups show concentration where the index has a link, not market share.',
      'The unrecorded majority makes any concentration ratio a floor.',
    ],
    conclusion:
      'Recorded ownership is concentrated in a few groups, but most brands in the index have no recorded parent at all.',
  },

  '/charts/kit-atlas/': {
    background:
      'A jersey graphic is a dated, free-licensed record of what a team wore. Measuring its largest colour area gives a reproducible swatch for each team-season.',
    priorArt:
      'Wikimedia Commons holds free-licensed jersey graphics. Six Wikipedia language editions carry team infoboxes with a body hex, a manufacturer and a season.',
    gap:
      'Colour histories are usually paywalled or image-only. A measured swatch with a maker and a date is rare under a free licence.',
    problem:
      'Two sources measure colour in different ways: the largest area of an image, and a hex stated in an infobox. They cannot be averaged.',
    aim: 'Build one row per team-season with a colour, a maker and a date, from free-licensed files and infoboxes.',
    objectives: [
      'Measure the largest colour area of each free-licensed jersey graphic.',
      'Read the body hex, maker and season from team infoboxes.',
      'Keep the two colour sources in separate columns and never add them.',
      'Report coverage for makers, dates and women’s teams.',
    ],
    hypothesis:
      'If free-licensed graphics are a usable proxy, the atlas should cover hundreds of teams, but coverage of makers and women’s teams will be thinner than coverage of colour.',
    axes: 'This page is a set of swatches, not a plotted series. Where colour is summarised, the vertical axis is the number of team-seasons and the horizontal axis is the colour family or maker.',
    derivation:
      'The dominant colour is the largest area of the image after quantisation, or the infobox body hex where no image exists. Team and season come from the file name or the infobox season field. The maker comes from a team infobox where the normalised name matched.',
    limits:
      '205 image rows and 102 infobox-hex rows, 307 rows in total. Only 165 are dated and 66 have a maker. One women’s team dominates the early atlas; 13 rows are women’s.',
    results: [
      'The atlas holds 307 team-seasons across 251 teams.',
      '165 rows are dated and 66 carry a manufacturer, across 34 makers.',
      '13 rows are women’s teams.',
    ],
    discussion: [
      'The atlas is wide in teams and thin in dates, makers and women’s coverage.',
      'Measured and stated colours answer different questions; mixing them would create a false series.',
    ],
    conclusion:
      'Free-licensed jersey graphics support a broad colour atlas, but not yet a complete record of makers or women’s teams.',
  },

  '/charts/sportive-fields/': {
    background:
      'A gran fondo field can be anything from a village ride to a 35,000-rider event. Field size is the first number that says what kind of event it is.',
    priorArt:
      'Organisers publish participant figures, and some timing partners publish finisher counts. No open register holds them together.',
    gap:
      'Field size is reported in press releases with different measures: starters, finishers, timed finishers or participants. They are not interchangeable.',
    problem:
      'Thirteen events were checked and only nine publish a citable number. Four cannot be placed, and their absence is information.',
    aim: 'Record one field-size figure per event, name the measure and mark whether the figure is official or secondary.',
    objectives: [
      'Check 13 sportives and gran fondos by hand.',
      'Classify each figure as official or secondary.',
      'Name the measure used by each event.',
      'Leave events with no citable number out, rather than estimate them.',
    ],
    hypothesis:
      'If field size is a stable property of an event, the same event should not need a different measure each year.',
    axes: 'Vertical: event. Horizontal: participants. Each bar states whether the figure counts starters, finishers or participants.',
    derivation:
      'Each figure is read from the organiser or a named secondary report on 2026-12-09. The measure is recorded with the number. No figure is modelled.',
    limits:
      'Nine events is not a sample of the sport. The four missing events are absent, not zero. A finisher count is not a starter count.',
    results: [
      'The nine citable events range from 1,200 to 35,000 participants.',
      'Six figures are official and three are secondary.',
      'The measure differs by event, so the bars are not one series.',
    ],
    discussion: [
      'The named measure is the honest part of the chart; a shared axis without it would invite a false comparison.',
      'Absence is shown as absence, not imputed from an earlier year.',
    ],
    conclusion:
      'Sportive fields span more than an order of magnitude, and even the basic count is measured in different ways.',
  },

  '/charts/wiki-corpus/': {
    background:
      'Wikipedia is the largest open record of cycling writing. Its size and shape say how much has been written, not what happened in the sport.',
    priorArt:
      'The MediaWiki API exposes categories and page sizes. A breadth-first crawl can census a whole topic under CC BY-SA.',
    gap:
      'The number of cycling articles is often quoted, but the concentration of text inside them is not.',
    problem:
      'Category totals overlap: one page can sit in several categories. Summing categories would double-count.',
    aim: 'Census the English Wikipedia cycling corpus and measure how the text is distributed across pages.',
    objectives: [
      'Crawl Category:Cycling three levels deep.',
      'Record article bytes and category membership.',
      'Plot the cumulative share of bytes by page rank.',
      'Never sum overlapping category totals.',
    ],
    hypothesis:
      'If Wikipedia coverage is concentrated, a small share of pages should hold a large share of the text.',
    axes: 'Vertical: cumulative share of corpus text, 0–100%. Horizontal: pages ranked largest first.',
    derivation:
      'Pages are ranked by wikitext bytes. The cumulative share is bytes up to that rank divided by total bytes. Each category count is checked against prop=categoryinfo.',
    limits:
      'The census counts English Wikipedia only, at one depth setting. Categories overlap, so the category table is not additive.',
    results: [
      'The corpus holds 7,304 articles and 76.7 MB of wikitext.',
      'The top 10% of pages hold 48% of the text.',
      'Category counts matched live categoryinfo with zero mismatches.',
    ],
    discussion: [
      'Concentration is the finding: the corpus is not a uniform encyclopedia of the sport.',
      'Size is not quality, and a long article can still be wrong.',
    ],
    conclusion:
      'The cycling corpus is large but concentrated: half its text sits in a tenth of the pages.',
  },

  '/charts/eurovelo/': {
    background:
      'EuroVelo is a network of long-distance signed routes across Europe. Its geometry is mapped in OpenStreetMap, which is open under ODbL and can be copied rather than redrawn.',
    priorArt:
      'The European Cyclists’ Federation publishes the official route lengths and development status. OpenStreetMap mappers record the signed lines as route relations.',
    gap:
      'The official lengths are not open data, and a continental map of the whole network at street detail is too heavy for one page.',
    problem:
      'A single detailed drawing of every route is tens of megabytes. The page needs a map that gains detail only where the reader looks.',
    aim: 'Measure every mapped EuroVelo route from its own OSM geometry and draw the network at five levels of detail.',
    objectives: [
      'Read each route relation from OpenStreetMap.',
      'Join member ways at shared nodes and measure with haversine.',
      'Build five simplified drawing levels from 2 km to 15 m.',
      'Draw on a canvas, with the detail fetched only for routes in view.',
    ],
    hypothesis:
      'If the network is mapped in OSM at usable detail, the mapped length should be close to the published length, with the difference explained by variants and spurs.',
    axes: 'This page is a map and a bar chart. The bar chart’s vertical axis lists routes; its horizontal axis is route length in km. The map has no numeric axis, only a stated drawing tolerance in metres.',
    derivation:
      'Member ways are de-duplicated and joined into chains at shared nodes. Length is haversine on the full geometry. Drawing copies use Douglas–Peucker at 2 km, 600 m, 200 m, 60 m and 15 m; the coarse levels load first.',
    limits:
      'This is the mapped network, not the built one. Development status is not held. Where two routes share a road, both are counted. The geometry is ODbL and is kept separate from CC BY data.',
    results: [
      '17 routes are drawn, with 76,599 km of mapped line.',
      'The longest route is EV6, from the Atlantic to the Black Sea.',
      'The drawing payload is about 2.1 MB for the coarse levels, not 13 MB.',
    ],
    discussion: [
      'Copying the OSM line is both a licence requirement and a quality decision: the line is the mapper’s record, not an approximation.',
      'The missing half is development status, which would say how much of each route is built.',
    ],
    conclusion:
      'The mapped EuroVelo network is 76,599 km across 17 routes, and it can be drawn at street detail without shipping the whole geometry at once.',
  },

  '/charts/eurovelo-climb/': {
    background:
      'Two routes of the same length can ask for very different effort. Climbing per kilometre is the missing half of a route length.',
    priorArt:
      'The EuroVelo geometry from OpenStreetMap gives the line. Mapzen Terrain Tiles on AWS Open Data give free elevation from SRTM, GMTED2010 and national models.',
    gap:
      'Official EuroVelo profiles are not open data. No free table gives climbing per route for the whole network.',
    problem:
      'Elevation sampled from a raster is smoothed by the pixel size, and short hills disappear. The result is a lower bound, not a bike-computer total.',
    aim: 'Estimate climbing, descent and high point for each EuroVelo route from a free elevation model.',
    objectives: [
      'Sample each route every 400 m.',
      'Read elevation from the terrarium tile at zoom 9.',
      'Sum ascent with a 10 m hysteresis.',
      'Divide by the measured OSM length and state the lower bound.',
    ],
    hypothesis:
      'If terrain drives effort, routes along the Mediterranean and the Iron Curtain should climb far more per kilometre than the Baltic coast route.',
    axes: 'Vertical: route. Horizontal: climbing in metres per kilometre. The bar length is the terrain estimate, not a measured ride.',
    derivation:
      'The joined line is sampled every 400 m. Elevation is read from a terrarium pixel and floored at 0 m over sea. A climb counts once it gains 10 m above the last turning point. Ascent is divided by the OSM length.',
    limits:
      'Sampling and hysteresis remove small hills. Pixels are about 180 m wide and mix national models at borders. The high point is the highest sampled pixel, not a surveyed summit.',
    results: [
      'The 17 routes climb 399,612 m in total.',
      'EV8 climbs 9.5 m per km; EV10 climbs 1.1 m per km.',
      'The highest sampled ground is 2,598 m on EV7.',
    ],
    discussion: [
      'The lower bound is honest but conservative: a rider’s device will show more climbing on rolling terrain.',
      'Surface, traffic and wind matter more to a tourer than mean gradient, and none is held.',
    ],
    conclusion:
      'EuroVelo routes differ by almost a factor of nine in climbing per kilometre, and every figure here is a stated lower bound.',
  },
  '/charts/cycle-casualties/': {
    background:
      'Every cyclist hurt on a British road is recorded by the police, one row per casualty. The table behind that record is open, and it carries age, sex and injury severity for each person.',
    priorArt:
      'DfT publishes the STATS19 tables and a yearly factsheet with the headline totals. Reporting on age usually quotes the total in each band; the split by severity within each band is in the file but rarely drawn.',
    gap:
      'A count answers where the harm is concentrated, not how bad it is. The same table can show both, and the two patterns point in opposite directions.',
    problem:
      'If injuries were equally severe at every age, the count and the severity share would peak in the same band. If they diverge, a policy aimed at the biggest group would miss the worst injuries.',
    aim:
      'Measure the number of pedal-cycle casualties in each age band in Great Britain in 2023, and the share of those casualties that were killed or seriously injured.',
    objectives: [
      'Keep only casualty_type 1 (pedal cycle) and drop records with no usable age.',
      'Split each band into fatal, serious and slight, and compute the killed-or-seriously-injured share.',
      'Draw counts as stacked bars, so the total and its severity split are read together.',
    ],
    hypothesis:
      'If younger riders fall more often and older riders are injured more gravely in the same fall, the count will peak young and the severity share will rise with age.',
    axes:
      'Vertical: age band, youngest at the top. Horizontal: casualties in 2023, 0 to 3,500 people. Bar segments show slight, serious and fatal injuries; the label gives the total and the killed-or-seriously-injured share.',
    derivation:
      'The DfT casualty table for 2023 (132,977 rows) is filtered to casualty_type 1, giving 14,999 pedal-cycle casualties. Age comes from age_of_casualty and is grouped into eight bands; 460 records without a stated age are excluded. Severity is casualty_severity. The table is data/derived/cycling-casualties.csv.',
    limits:
      'These are reported casualties: slight injuries are under-reported, and no cycling distance by age is held, so the bars are counts and not risk. The data covers Great Britain, not the United Kingdom. Police severity coding changed over the years, and no cause, junction or other vehicle is used here.',
    results: [
      '14,999 pedal-cycle casualties were recorded in Great Britain in 2023, of which 87 were fatal.',
      'The count peaks at 25–34, with 3,266 casualties, then falls steadily with age to 215 at 75 and over.',
      'The killed-or-seriously-injured share rises from 18% at 0–15 to 42% at 75 and over, against 25% across all ages.',
      'Casualties aged 55 and over are 17% of the total but 25% of the fatal and serious injuries, and 37% of that group is killed or seriously injured.',
    ],
    discussion: [
      'The two patterns are consistent with exposure and with fragility: more young riders on the road, more serious injury per fall at older ages. This table can separate neither.',
      'Men are the large majority of casualties in every band, which reflects who rides and how far, not a measured risk per rider.',
      'Without a distance denominator by age, the 25–34 peak cannot be called the most dangerous age.',
    ],
    conclusion:
      'In 2023 the most cyclists were hurt at 25–34, while the injuries were most severe at 75 and over. Both facts come from one open police table, and neither is a measure of risk.',
  },
  '/charts/cycle-speed/': {
    background:
      'A posted speed limit is the one number a road carries for every user. It sets how fast a driver may go and how much time each side has to see the other, so it is a natural place to look for a difference in injury.',
    priorArt:
      'DfT publishes casualty counts by road type and by speed limit in its annual tables. The per-casualty file carries the limit on every collision, so the severity split within each limit can be drawn rather than inferred.',
    gap:
      'The age and other-vehicle charts each hold one variable. Neither says whether the road itself, as marked by its limit, changes how badly a cyclist is hurt.',
    problem:
      'If the limit made no difference, the killed-or-seriously-injured share would be flat across limits. If it rises with the limit, the count and the severity point at different roads.',
    aim:
      'Measure the number of pedal-cycle casualties and the killed-or-seriously-injured share at each posted speed limit in Great Britain in 2023.',
    objectives: [
      'Join every pedal-cycle casualty to its collision and read the posted limit.',
      'Split each limit into fatal, serious and slight, and compute the killed-or-seriously-injured share.',
      'Draw the counts as stacked bars so the size of each group and its severity read together.',
    ],
    hypothesis:
      'If impact speed drives injury, the severity share will rise with the posted limit even though most casualties are on low-limit urban roads.',
    axes:
      'Vertical: posted speed limit in mph, lowest at the top. Horizontal: casualties in 2023, 0 to 9,000 people. Bar segments are slight, serious and fatal injuries; each label gives the total and the killed-or-seriously-injured share.',
    derivation:
      'The 14,999 pedal-cycle casualty rows from the 2023 casualty table are joined to the collision table on collision_index. The posted limit is the collision speed_limit field. All 14,999 casualties carry one of the six limits shown, so nothing is dropped or grouped. Severity is casualty_severity. The table is data/derived/cycling-speed-limit.csv.',
    limits:
      'A posted limit is not a measured speed: the chart says nothing about how fast any vehicle was going. No traffic count or distance is held, so it cannot compare risk per mile between road types. The limit also stands in for the place: 20 mph roads are urban and often newer schemes, 60 mph roads are rural. Slight injuries are under-reported, which flatters the low-limit roads. STATS19 covers Great Britain.',
    results: [
      '8,922 of 14,999 casualties (59%) were on a 30 mph road, and 4,305 (29%) on a 20 mph road.',
      'The killed-or-seriously-injured share is 20% at 20 mph, 24% at 30, 34% at 40, 39% at 50, 44% at 60 and 41% at 70.',
      '60 mph roads hold 4% of the casualties but 8% of the killed and seriously injured.',
      'Across all 14,999 casualties, 3,728 (25%) were killed or seriously injured.',
    ],
    discussion: [
      'The count and the severity point at different roads: most harm happens at 20 and 30 mph because that is where most cycling and most junctions are, while the worst harm per casualty is on rural 60 mph roads.',
      'The 70 mph group is small, 51 casualties, and its share is lower than 60 mph, so the top of the curve should not be read as a peak.',
      'Without exposure, the chart cannot say whether a 60 mph road is more dangerous per mile or simply has faster impacts when a crash happens.',
    ],
    conclusion:
      'In 2023 the share of hurt cyclists killed or seriously injured rose from one in five on 20 mph roads to two in five on 60 mph roads, while most casualties were counted on 30 mph roads. The limit marks the severity, not the risk per mile.',
  },

  '/charts/route-reuse/': {
    background:
      'A race route is a promise to the rider and to the town it passes through. Some races return to the same roads every year; others redraw the map. The difference is visible in the route files, if the same race is compared with itself.',
    priorArt:
      'Race previews describe the course change in words. The open GPX deposit behind the race pages holds one trace per edition, so the overlap between two editions can be measured rather than described.',
    gap:
      'No held table said how much of a course returns. The race pages draw one edition at a time, and the map draws all routes together without asking which of them are the same road.',
    problem:
      'If every race kept its course, route files would repeat and the map would show one line per race. If every race changed, the map would show a new line each year. The truth is likely to differ by race type.',
    aim:
      'Measure how much of its route each race shares with its next held edition, and compare one-day races with stage races.',
    objectives: [
      'Rasterise every held course onto a 1.1 km grid.',
      'Compare consecutive editions of the same race with the Jaccard index.',
      'Split the pairs by the stage flag and draw the distribution of shared route.',
    ],
    hypothesis:
      'If a one-day classic is tied to its roads and a stage race is planned anew each year, one-day pairs will cluster near 1 and stage pairs near 0.',
    axes:
      'Horizontal: the share of route cells the two editions have in common, in five bands from 0–20% to 80–100%. Vertical: the share of pairs in that band, 0 to 80%. Violet bars are one-day races, orange bars are stages.',
    derivation:
      'Each drawn line from DT-017 is walked segment by segment and every 0.01 degree cell it crosses is recorded. Two consecutive editions of the same race are compared as shared cells divided by all cells either edition touches. Pairs with fewer than 10 cells on either route, and two same-season pairs, are dropped. The stage flag is joined from DT-003. The table is data/derived/route-reuse.csv.',
    limits:
      'The grid measures shared ground, not the same ride: a reversed course counts as shared, and a parallel new road does not. The GPX files are community traces, so a change of provider can look like a change of route. The deposit covers 2017–2023 only, and a stage that is renamed between seasons is absent rather than zero. No distance weighting is applied, so a short circuit and a 250 km classic count once each.',
    results: [
      '3,945 consecutive edition pairs across 3,712 races are compared, 1,131 one-day and 2,814 stage.',
      'The median one-day pair shares 54% of its route; the median stage pair shares 0%.',
      '37% of one-day pairs keep at least 80% of the route, against 11% of stage pairs.',
      '75% of stage pairs keep under 20% of the route, against 36% of one-day pairs.',
      'Trofeo Matteotti, Trofej Porec and the Australian Road National Championships return the same course in every held edition.',
    ],
    discussion: [
      'The two distributions barely overlap in the middle: a race either returns to its roads or replaces them. That is a property of the event, not a trend over the seven years.',
      'The stage result is partly a naming effect: a stage race that keeps its start town but changes the finishing climb is a new route by this measure, and that is the correct reading for a rider.',
      'A race-page map of all editions would make the same point one race at a time, and is the natural next step.',
    ],
    conclusion:
      'In the held record, one-day races reuse about half their route from one edition to the next and stage races almost none. The route file is a stable object for a classic and a new object for a stage.',
  },

  '/charts/cycle-collisions/': {
    background:
      'A casualty record says a person was hurt; it does not say what they were hurt by. The DfT publishes a separate vehicle table for the same collisions, and the two can be joined row for row.',
    priorArt:
      'Road safety reporting usually gives the total killed and injured, and sometimes a breakdown by vehicle type at national level. The per-casualty join that names the other vehicle in the same collision is in the open files, and it is rarely drawn.',
    gap:
      'The age chart shows who is hurt. It cannot show whether the harm comes from cars, vans, lorries or from the road itself, and those imply different policies.',
    problem:
      'If most casualties involve cars, a measure aimed at cars reaches most of the harm. If a small group has a much higher share of serious injury, the count alone would miss it.',
    aim:
      'Name the other vehicle for every pedal-cycle casualty recorded in Great Britain in 2023, and measure the killed-or-seriously-injured share within each group.',
    objectives: [
      'Join each casualty to its own vehicle row on collision and vehicle reference.',
      'Count every other vehicle in the same collision, and group the types with the DfT code.',
      'Draw the counts as stacked bars so the size of each group and its severity split read together.',
    ],
    hypothesis:
      'If cars dominate the traffic around cyclists, they will dominate the casualties; if severity depends on the mass of the other vehicle, vans and lorries will carry a higher share of serious injury than cars.',
    axes:
      'Vertical: the other vehicle, largest group at the top. Horizontal: casualties in 2023, 0 to 12,000 people. Bar segments are slight, serious and fatal injuries; each label gives the total and the killed-or-seriously-injured share.',
    derivation:
      'The 14,999 pedal-cycle casualty rows from the 2023 casualty table are joined to the vehicle table on collision_index and vehicle_reference, which names the cyclist\u2019s own vehicle. Every other vehicle row in the collision is counted, except pedal cycles, so a solo fall and a bike-bike crash both read as no motor vehicle. Types are grouped by the DfT vehicle_type code. 0 casualties were unmatched. The table is data/derived/cycling-other-vehicle.csv.',
    limits:
      'The vehicle table records what was in the collision, not who caused it. A record with no other vehicle can be a solo fall, a bike-bike crash or a driver who left the scene, and slight injuries are under-reported, so the severity share of that small group may be inflated. There is no exposure denominator: the chart says what cyclists were hurt with, not the risk of each vehicle type. STATS19 covers Great Britain, and severity is police-reported.',
    results: [
      '11,751 of 14,999 casualties (78%) were in a collision with a car or taxi, and 2,665 of those were killed or seriously injured (23%).',
      '1,431 casualties (10%) involved a van or lorry, with a 28% killed-or-seriously-injured share.',
      '796 casualties (5%) had no motor vehicle involved, and 45% of them were killed or seriously injured.',
      'Motorcycles were the other vehicle for 325 casualties (2%), with the lowest severity share at 21%.',
      'Across all 14,999 casualties, 3,728 (25%) were killed or seriously injured.',
    ],
    discussion: [
      'The count and the severity point different ways. Cars account for most of the harm because they are most of the traffic; the no-motor-vehicle group is small but far more severe per casualty.',
      'The severity gradient by other vehicle is weaker than the gradient by age, which suggests that who is hit matters less than how the record is made.',
      'A police record with no other vehicle is not proof that none was there, so the 45% figure should be read as a property of the record as much as of the crash.',
    ],
    conclusion:
      'In 2023, four in five cyclists hurt in Great Britain were in a collision with a car or taxi, and the small group with no motor vehicle involved carried the highest share of serious injury. Neither number is a risk per kilometre.',
  },

  '/charts/rider-power/': {
    background:
      'Power is the direct measure of what a rider does: watts per kilogram over a stated duration. The relationship between power and duration is the closest thing cycling has to a physiological fingerprint.',
    priorArt:
      'Critical-power and W′ models are standard in the literature. GoldenCheetah OpenData publishes anonymised rider files under CC0; the per-activity peak table summarises each ride without releasing second-by-second data.',
    gap:
      'Published power curves often come from a lab sample of a dozen riders or from a single team. The open record is large but self-selected, and most charts do not show the spread behind the median.',
    problem:
      'If the drop from five seconds to an hour were uniform, one ratio would describe every rider. If riders differ, the median hides a range wide enough to change what a training target means.',
    aim:
      'Measure the median and the 10th–90th percentile of best W/kg at five durations across the riders in one OpenData shard.',
    objectives: [
      'Keep bike and virtual-ride activities only, and the best value per rider at each duration.',
      'Report the median and p10–p90 across riders, with the count behind every point.',
      'Draw the curve on a log duration axis so five seconds and one hour can sit together.',
    ],
    hypothesis:
      'If the curve is steep at short durations and flat at long ones, the ratio between five seconds and an hour will be an order of magnitude, and the percentile band will widen at short efforts.',
    axes:
      'Vertical: best power in watts per kilogram, 0 to 20. Horizontal: effort duration on a log scale, 5 seconds to 60 minutes. The band is the 10th–90th percentile across riders.',
    derivation:
      'One parquet shard of the GoldenCheetah activities table (300,448 rows) is filtered to Bike and VirtualRide. For each rider, the maximum of 5s_peak_wpk, 1m_peak_wpk, 5m_peak_wpk, 20m_peak_wpk and 60m_peak_wpk is kept. The median and percentiles are taken across riders. The table is data/derived/rider-power.csv.',
    limits:
      'Riders chose to share their files and are more likely to own a power meter. A best effort is not a laboratory test, no body mass, training history or sex is used here, and a rider who never rode an hour has no 60-minute point. The sample is one shard, not the full deposit.',
    results: [
      'Median 5-second power is 12.44 W/kg; median 1-minute power is 6.31 W/kg.',
      'Median 5-minute power is 4.41 W/kg and 20-minute power is 3.77 W/kg.',
      'Median 60-minute power is 3.26 W/kg, 3.8 times lower than the 5-second value.',
    ],
    discussion: [
      'The band is widest at short durations, so a five-second target depends heavily on the rider, while an hour target is more tightly clustered.',
      'The 60-minute point has fewer riders, because a full-hour maximal effort is rare in training files.',
      'Without second-by-second data, the page cannot separate aerobic fitness from pacing or from the terrain of the ride.',
    ],
    conclusion:
      'Across 626 riders, the median holds 3.3 W/kg for an hour and 12.4 for five seconds. That is a description of a self-selected open dataset, not a benchmark for the sport.',
  },
  '/charts/bike-industry/': {
    background:
      'Bicycles are manufactured, and manufacturing leaves a statistical trace: turnover, employment and value added, collected by every EU state under one industry code.',
    priorArt:
      'Eurostat publishes structural business statistics for NACE 30.92 (bicycles and invalid carriages). Trade bodies publish market estimates, but not as open country-level tables that can be checked.',
    gap:
      'Market-size claims usually move straight from a press release to a headline. The official manufacturing table is open and has not been used to show how much value each country adds per worker.',
    problem:
      'If every country made bicycles the same way, turnover per worker would be similar. If it varies by a factor of four, the industry is not one thing: it includes volume assembly and high-value production.',
    aim:
      'Report turnover, employment and turnover per person for Europe’s largest bicycle-manufacturing countries in 2023.',
    objectives: [
      'Read turnover and employment for NACE 30.92 from the Eurostat API.',
      'Compute turnover per person employed, and state the EU-27 aggregate separately.',
      'Draw the ten largest countries on one turnover scale, with the per-person value on each bar.',
    ],
    hypothesis:
      'If value per worker varies widely between countries, the sector is not a single market with one cost structure, and a European average hides the difference.',
    axes:
      'Vertical: country, sorted by turnover. Horizontal: turnover in millions of euros, 2023, from 0 to 2,500. The label on each bar gives turnover and turnover per person.',
    derivation:
      'Eurostat sbs_ovw_act is queried for NACE C3092, indicators NETTUR_MEUR and EMP_NR, for 2021–2023 and eleven geographies. Turnover per person is turnover in euros divided by persons employed. The table is data/derived/bike-industry.csv.',
    limits:
      'NACE 30.92 includes invalid carriages. The table covers 2021–2023 only, so no trend is claimed, and the EU-27 row is an aggregate, not the sum of the ten countries shown. Employment counts persons, not full-time equivalents.',
    results: [
      'EU-27: €10.7 bn turnover and 38,029 people employed in 2,440 enterprises in 2023.',
      'Germany has the largest turnover at €2.22 bn; the Netherlands is second at €1.72 bn.',
      'Turnover per person is €623k in the Netherlands, €283k in Germany and €135k in Romania.',
    ],
    discussion: [
      'High turnover per worker can mean high-value products, a specialised export role, or a small domestic base; the table cannot separate them.',
      'The ten countries shown account for €8.8 bn of the €10.7 bn EU total, so the ranking is stable but not complete.',
      'Manufacturing is not the market: retail, imports and sales volumes are held nowhere in this branch.',
    ],
    conclusion:
      'Europe’s bicycle manufacturing is concentrated in a few countries and very unequal in value per worker, from €135k to €623k. The official table supports that, and nothing about retail or trade.',
  },
  '/charts/pageviews/': {
    background:
      'Attention leaves a trace. Every view of a Wikipedia article is counted, and the count is published monthly without a login or a key.',
    priorArt:
      'The Wikimedia pageviews API publishes per-article monthly views under CC0. Broadcast audiences and search volume are measured too, but not as open per-page series.',
    gap:
      'Claims about cycling losing or gaining interest usually rest on broadcast figures or on a single race. The free, per-page record has not been used to show the calendar inside attention.',
    problem:
      'If interest were steady, the monthly lines would be flat between races. If the calendar drives it, each page should spike in its own month and fall back to a lower floor.',
    aim:
      'Measure monthly views for the Tour, Giro and Vuelta pages over five full years, and separate the seasonal shape from the annual level.',
    objectives: [
      'Fetch monthly, all-access, user-agent views for the three pages from the Wikimedia API.',
      'Plot the raw series on one shared vertical scale, with no smoothing.',
      'Compare annual totals for 2021–2025 and state that 2026 is incomplete.',
    ],
    hypothesis:
      'If the race calendar drives attention, each page peaks in its race month; if the sport is losing attention, the July peak will shrink while the calendar stays fixed.',
    axes:
      'Vertical: monthly pageviews, 0 to 480,000, on one scale for all three pages. Horizontal: month, January 2021 to November 2026.',
    derivation:
      'The API returns one record per month per article. Records are copied to data/derived/pageviews.csv without smoothing. The chart draws the raw series; annual totals are simple sums of the twelve monthly values.',
    limits:
      'A view is a page request, not a reader. Apps, mirrors and search previews are excluded, and the same person can produce many views. The English pages cover the races unevenly, and 2026 has eleven months, not twelve.',
    results: [
      'Tour de France: 1,531,000 views in 2022 and 720,000 in 2025.',
      'The highest month is July 2023 with 449,915 views.',
      'The Giro peaks in May and the Vuelta in August, but both stay far below the Tour.',
    ],
    discussion: [
      'The seasonal shape is stable, which suggests the calendar still organises attention.',
      'The falling floor and the smaller July peak point to a loss of interest, a change in search behaviour, or both; the pageview record cannot separate them.',
      'English pageviews are not the sport’s audience: a race can grow in another language while this line falls.',
    ],
    conclusion:
      'Attention still follows the race calendar, but the Tour page drew about half as many views in 2025 as in 2022. That is a reading of one encyclopedia, not a broadcast audience.',
  },
  '/charts/bike-prices/': {
    background:
      'A bicycle has a list price, and the catalogue records it for most models. Price is the one machine fact that connects the product to the market, even without sales.',
    priorArt:
      'Bike Book records an original MSRP and its currency per model-year. Trade bodies publish market values, but not as an open per-model table, and no open source carries actual transaction prices.',
    gap:
      'Price claims are usually made from a handful of flagship models or from a market report that cannot be checked. The catalogue has not been used to show the median across categories, and currency mixing makes naive averages wrong.',
    problem:
      'If every category became dearer at the same rate, the lines would stay parallel. If road bikes separated from city bikes, the gap would widen and the product mix would be part of the story.',
    aim:
      'Measure the median original US list price of each category by model year, in one currency, and say what the catalogue can and cannot support.',
    objectives: [
      'Read only model-years priced in USD, with no conversion.',
      'Take the median and the interquartile range per category and year, with a minimum of 10 models.',
      'Draw the four categories on one 0–5,000 dollar scale and report the sample behind each year.',
    ],
    hypothesis:
      'If the road median rises faster than the city median, the change is in the product mix and positioning, not in the cost of making any bicycle.',
    axes:
      'Vertical: median original list price in US dollars, from 0 to 5,000. Horizontal: model year, 2010 to 2026. One line each for road, gravel, mountain and city.',
    derivation:
      'For each model-year, the original_msrp is read where the currency is USD, divided by 100 because Bike Book stores cents, and grouped by activity and year. The median is taken where the group has at least 10 models. The table is data/derived/bike-prices.csv, built by scripts/bikebook_ingest.py.',
    limits:
      'These are original list prices, not prices paid. Discounts, tax, import duty and clearance sales are absent. The model mix behind a year changes, so a rise can come from a richer catalogue; 2026 is a model year, not a completed sales year. Non-USD markets are excluded, not converted.',
    results: [
      'Road: median $1,960 in 2010 and $4,674 in 2026, a 2.4-fold rise.',
      'Mountain: $1,699 in 2010 and $3,399 in 2026.',
      'Gravel: $1,700 in 2011 and $3,999 in 2026.',
      'City: $484 in 2010 and $589 in 2026, almost flat.',
    ],
    discussion: [
      'The four lines separate, so a single “bike prices doubled” claim would hide the category that did not move.',
      'The catalogue grows over time, and expensive categories gain more models, which shifts the median without any model becoming dearer.',
      'Without sales or build mass, the page cannot say whether the buyer got more bicycle for the money.',
    ],
    conclusion:
      'In US list prices, the median road, gravel and mountain model roughly doubled or more since 2010, while the median city bike stayed near $500. That is a catalogue fact, not a market fact.',
  },
  '/charts/bike-fit/': {
    background:
      'Stack and reach are the two numbers that place a rider on a bike: reach is the horizontal distance from the bottom bracket to the top of the head tube, stack is the vertical one. They are the only geometry values published for almost every model.',
    priorArt:
      'Bike Book publishes one JSON file per make, year and model, with a geometry block for each named size. Manufacturer charts and Geometry Geeks publish the same measures, but without an open licence.',
    gap:
      'Fit is usually described in adjectives — relaxed, aggressive, endurance — without the numbers behind them, and the two axes are often drawn on separate charts, so the trade-off between reach and height is invisible.',
    problem:
      'If gravel bikes were only road bikes with wider tyres, their stack and reach clouds would sit on top of each other. If they are a different fit, one of the two medians must move.',
    aim:
      'Measure the published stack and reach of every road and gravel size in Bike Book, and compare the two categories on one scale.',
    objectives: [
      'Count every named size with both stack and reach into 20 mm × 20 mm cells.',
      'Draw road and gravel panels on one shared 340–460 mm reach and 480–720 mm stack scale.',
      'Report the weighted median fit of each category, and state how many sizes had to be dropped.',
    ],
    hypothesis:
      'If fit differs, the medians will separate along stack, because reach is fixed by the rider’s arm length while stack is the choice the maker makes about posture.',
    axes:
      'Vertical: stack in mm, from 480 to 720. Horizontal: reach in mm, from 340 to 460. Colour: road in violet, gravel and cyclocross in orange; opacity is the number of size rows in the cell, on one scale for both panels.',
    derivation:
      'Each Bike Book file with foot-pedal propulsion only is read once. A size enters the table only if both stack and reach are numeric; 68,245 sizes lacked one and were dropped. Cell counts are size rows; the median is weighted by those rows. The table is data/derived/bike-fit.csv, built by scripts/bikebook_ingest.py.',
    limits:
      'The table counts what makers published, so a brand with six sizes weighs more than one with three. Bins include sizes that never sold, and no rider measurement, sales figure or model popularity is held. The medians describe the published range, not the bikes people ride.',
    results: [
      'Road: 36,707 size rows from 33,831 models, median 550 mm stack and 390 mm reach.',
      'Gravel and cyclocross: 23,212 size rows from 21,787 models, median 590 mm stack and 390 mm reach.',
      'The median reach is identical; the median stack is 40 mm higher for gravel.',
    ],
    discussion: [
      'The shared reach median is the control: if gravel were simply a taller bike all over, reach would move too.',
      'The extra stack is consistent with a more upright posture, but the table cannot say whether that is the maker’s intent or a response to demand.',
      'Because the rows are sizes and not sales, a shift in what is published can look like a shift in what is ridden.',
    ],
    conclusion:
      'On the published record, gravel keeps road reach and adds about 40 mm of stack. The fit difference is real in the catalogue and unmeasured on the road.',
  },
  '/charts/tyre-width/': {
    background:
      'The widest tyre a maker lists for a model is a published fact that sits between frame design and rider choice. It can be counted by year and by category.',
    priorArt:
      'Bike Book records wheels and tyre widths per model. Manufacturer sites state clearance, but a clearance figure is not the tyre the bike ships with, and no open table of build weights or sales exists.',
    gap:
      'The common claim that road tyres became wider is usually supported by a handful of flagship models. No open record shows the median across the catalogue, and the early years are thin enough to mislead if drawn without a minimum.',
    problem:
      'If road, gravel and mountain all widened at the same rate, the categories would preserve their gaps. If road widened faster, the categories would converge.',
    aim:
      'Measure the median widest factory tyre for road, gravel and mountain models by year, and state where the record is too thin to draw.',
    objectives: [
      'Take one tyre value per model: the widest tyre_width on its wheels.',
      'Group models by activity and model year, and suppress year-category groups with fewer than 5 models.',
      'Draw the three medians on one 20–65 mm scale with the model count behind each point.',
    ],
    hypothesis:
      'If road adopted the gravel tyre, the distance between the road and gravel medians should fall while both rise.',
    axes:
      'Vertical: median widest factory tyre in mm, from 20 to 65. Horizontal: model year from 2010 to 2026. One line each for road, gravel and cyclocross, and mountain.',
    derivation:
      'Each model is read once at its final year, its widest tyre_width is taken from the wheels block, and models are grouped by Bike Book activity and year. The median is computed only where the group has at least 5 models. The table is data/derived/bike-tyres.csv, built by scripts/bikebook_ingest.py.',
    limits:
      'The value is the listed tyre, not the frame clearance, so a bike that fits 32 mm but ships on 25 mm counts as 25. E-bikes are excluded. Early gravel years rest on tens of models, and Bike Book’s catalogue is not a sales record.',
    results: [
      'Road: median 23 mm in 2010, 28 mm in 2026.',
      'Gravel and cyclocross: median 34 mm in 2010, 44 mm in 2026.',
      'Mountain: median 61 mm in 2026, the widest of the three.',
    ],
    discussion: [
      'The road line rises while the gravel line rises faster, so the gap did not close.',
      'The catalogue can show what makers listed; it cannot show whether riders changed tyres after purchase.',
      'The 2010 gravel median rests on 25 models, so the start of that line is the weakest point on the page.',
    ],
    conclusion:
      'Road bikes now ship on 28 mm, up from 23 mm in 2010. Gravel moved further, from 34 mm to 44 mm, so the gap widened and the categories remain distinct in the catalogue.',
  },

  '/charts/bike-geometry/': {
    background:
      'Every bike catalogue records shape as stack and reach. Counting those numbers across the whole Bike Book catalogue shows what each kind of bike is, not only what one model is.',
    priorArt:
      'The Bike Book project publishes the model files under CC BY-SA 4.0, and this site already charts stack and reach for road and gravel (CH-026). That page leaves out mountain, city, BMX and track.',
    gap:
      'No open chart puts every category on one shared stack-and-reach scale. Without it, a reader cannot see how far apart the categories sit or how much they overlap.',
    problem:
      'A catalogue is not a market, and makers measure geometry in their own way. A map can show shape, but it cannot show sales, fit or quality.',
    aim:
      'Bin every pedal-bike size with stack and reach at 20 mm, draw one panel per category, and state what the grid leaves out.',
    objectives: [
      'Read every Bike Book model once and keep pedal bikes only.',
      'Map activities to six categories and bin reach and stack at 20 mm.',
      'Count the size rows and distinct models in each cell.',
      'Print the medians and every exclusion on the page.',
    ],
    hypothesis:
      'If the categories are different machines, their medians should separate by more than one 20 mm bin. If they are marketing labels, the medians should sit on top of each other.',
    axes:
      'Horizontal: reach in millimetres, 340–460 mm in 20 mm cells. Vertical: stack in millimetres, 480–700 mm in 20 mm cells. One panel per category on a shared scale.',
    derivation:
      'Every JSON file with type bike, propulsion exactly foot-pedal and a mapped activity is read once. Each named size with both stack and reach becomes one size row and is placed in a 20 mm bin. Models counts distinct Bike Book ids per bin. Medians are computed on the raw rows, not the bins. The table is data/derived/bike-geometry-all.csv.',
    limits:
      '75,687 size rows have no stack or reach, and 10,803 fall outside the grid; both are counted and absent from the picture. The catalogue spans 1996–2027 and many countries, and the chart shows no year. Makers measure geometry differently. No price, weight or sales figure is used.',
    results: [
      '127,979 pedal sizes carry stack and reach; 117,176 fall in the grid.',
      'Road median 557 / 386 mm, gravel 583 / 388, mountain 615 / 440, city 593 / 395, BMX 563 / 410, track 517 / 406.',
      'The fullest cell is mountain at 420 / 600 with 4,504 sizes from 4,187 models.',
      'Mountain sits 58 mm taller and 54 mm longer than road.',
    ],
    discussion: [
      'Mountain and road barely meet, which fits different terrain and contact points.',
      'Gravel is a taller road bike at the same reach, which fits endurance geometry rather than race geometry.',
      'City bikes sit near gravel, so the label hides a shared shape. BMX and track rest on small samples (335 and 740 sizes) and cannot carry a trend.',
    ],
    conclusion:
      'The catalogue separates into distinct shapes: mountain is the tallest and longest, road the lowest and shortest, and gravel is a road bike raised by 26 mm.',
  },

  '/charts/groupset-price/': {
    background:
      'Groupset makers sell a ladder of series from entry to race level, and buyers read the name as a short signal of quality. Bike Book records the series and the original list price for many models, so each rung can be given a price band.',
    priorArt:
      'CH-030 prices bikes by model year and category; CH-026 and CH-027 describe fit and tyre width. None of them splits the catalogue by groupset, so the part that carries much of the price has had no page.',
    gap:
      'A total bike price hides which part sets it. A groupset total hides the bike the groupset sits on. The series-level band is the table neither view can show alone.',
    problem:
      'The groupset is one part of a bike. A cheap frame with a dear groupset can cost more than a dear frame with a cheap one, so a series median describes the bikes that carried it, not the groupset alone.',
    aim:
      'Put a USD list-price band on every groupset series with at least 100 priced model-years, and state the band rather than a single rank.',
    objectives: [
      'Keep complete pedal bikes with a USD list price from 2015 to 2026.',
      'Label each model with its manufacturer and series, and keep only series with 100 or more priced model-years.',
      'Draw the 25th to 75th percentile as a bar with the median marked, ordered by median price.',
      'State that a list price is not a transaction price and that the frame is not controlled.',
    ],
    hypothesis:
      'If the series name sets much of the price, the medians should rise in order within each brand and the middle halves should separate, even with the frame and year uncontrolled.',
    axes:
      'Vertical: 32 groupset series, ordered by median price. Horizontal: original list price of the complete bike in USD, 0 to 13,000. Bar = 25th to 75th percentile; line = median.',
    derivation:
      'Every Bike Book model with type bike, propulsion exactly foot-pedal and model_configuration complete is read. A model-year enters when its years block holds a USD original_msrp for 2015–2026 between 100 and 30,000 dollars; the stored cents are divided by 100. The groupset label is manufacturer plus series, trimmed. A series stays with 100 or more priced model-years. Medians and quartiles are linear-interpolated order statistics. The table is data/derived/bike-groupset-price.csv.',
    limits:
      'List prices only: discounts, taxes and currency are outside the table. Frame, wheels, year and category are not controlled, so a series median describes its bikes. A series label is broad and changes over time; an 11-speed 105 and a 12-speed 105 share a row. E-bikes, framesets and non-USD prices are excluded, so the ladder is the US list market. A missing price is absent, not zero.',
    results: [
      'Shimano Tourney has a $499 median on 1,134 model-years; SRAM Red has $10,348 on 249, about 20.7 times as much.',
      'The Shimano road ladder is 105 $2,425 (n=686), Ultegra $4,599 (n=697) and Dura-Ace $8,999 (n=261).',
      'The SRAM road ladder is Apex $2,500 (n=272), Rival $4,494 (n=404), Force $6,699 (n=420) and Red $10,348 (n=249).',
      'The bands are wide: Dura-Ace runs from $6,200 to $11,795 at the quartiles.',
    ],
    discussion: [
      'The order inside each brand is clean, which fits a real product ladder rather than random catalogue noise.',
      'The two brands do not line up rung for rung: Rival sits at about 1.9 times the 105 median.',
      'The wide middle half is the finding: a groupset name sets a band, and the frame can move a bike within it.',
    ],
    conclusion:
      'Across 12,794 priced model-years, the groupset name marks a clear price ladder from about $500 to about $10,300, but it sets a band, not a price.',
  },

  '/charts/bike-weight/': {
    background:
      'Bike Book publishes a total weight for many model sizes and a list price for many model years. The two fields are separate, so they are rarely read together.',
    priorArt:
      'Shop pages quote a weight for one size and a price for one build. The catalogue-wide pattern, across categories and price bands, is not published.',
    gap:
      'A single model tells a shopper what one bike weighs. It cannot say what an extra dollar buys across the market, or whether it buys anything at all off the road.',
    problem:
      'Price and weight move together on some categories and not on others. A chart has to separate the category from the price, and must state how much of the catalogue carries a weight.',
    aim:
      'Measure the median weight of a model-year in each 500-dollar price band, by category, and state the coverage.',
    objectives: [
      'Read every complete pedal bike with a USD price from 2015 to 2026.',
      'Take one weight per model-year: the median total_weight across its sizes.',
      'Bin price in 500-dollar bands and draw median weight per band and category.',
      'State coverage, the small cells and the difference between a catalogue figure and a measured build.',
    ],
    hypothesis:
      'If weight is what the money buys, the road and gravel lines should fall steeply with price, and the mountain line should stay flat.',
    axes:
      'Vertical: total vehicle weight in kilograms, 6 to 16, median across the model’s sizes. Horizontal: original USD list price in 500-dollar bands from 0, with the last band open at 12,000.',
    derivation:
      'Complete pedal bikes are read from the Bike Book catalogue. Weight is sizes[].geometry.total_weight in kilograms, kept at 4–40 kg and reduced to a median per model-year. Price is the original MSRP in USD cents divided by 100, 2015–2026 and $100–30,000. A band is drawn only with at least 3 models. The table is data/derived/bike-weight-price.csv.',
    limits:
      'The weight is the maker’s published figure for a size, not a measured build. Only 38.1% of USD-priced model-years carry a weight. E-bikes and framesets are excluded, no exchange rate is used, and price is list price, not street price. Track has 32 models and the dearest bands are thin.',
    results: [
      'Road falls from 11.7 kg under $500 to 6.6 kg at $10,000–10,500, a drop of 5.1 kg.',
      'Mountain falls from 13.8 kg to 13.3 kg over the same range, a drop of 0.5 kg.',
      'Gravel falls from 13.2 kg to 8.7 kg; city from 12.8 kg to 10.2 kg.',
      'The open $12,000+ band has the lowest median of all bands with 30 or more models, at 7.4 kg.',
    ],
    discussion: [
      'On the road, money buys grams; on the trail it buys suspension, tyre volume and strength instead.',
      'Most of the road fall happens below $4,000, so the first upgrade buys more weight than the last.',
      'Without sales, the chart describes the catalogue, not what riders buy.',
    ],
    conclusion:
      'A road bike loses 5.1 kg between the cheapest and dearest bands; a mountain bike loses 0.5 kg. The difference is what the extra money is spent on.',
  },

  '/charts/bike-change/': {
    background:
      'Bike Book lists bicycle models with their parts. The same fields are recorded across thirty years, so a change in the catalogue can be counted year by year.',
    priorArt:
      'Trade press and maker catalogues describe the move to disc brakes and wide-range gearing, but usually with a date or a single model, not with a share of the whole catalogue.',
    gap:
      'A claim that everyone moved to disc brakes has no denominator. This page gives one: the share of model-years with a recorded brake, gear, wheel or material field.',
    problem:
      'A catalogue mixes cheap city bikes, road bikes and mountain bikes. A share can move because the mix changed, not because one design won. The page must use one denominator per field and must not read the catalogue as sales.',
    aim:
      'Count the share of pedal-bike model-years using disc brakes, carbon frames, 12-speed gears and 650b wheels, 2012–2026, and name the crossing years.',
    objectives: [
      'Read every Bike Book model file with type bike and foot-pedal propulsion.',
      'Count a model’s specification in each year it is listed.',
      'Use a separate denominator for each field and print it.',
      'Draw four panels on one 2012–2026 year axis and name the disc crossing.',
    ],
    hypothesis:
      'If the industry converged on one design, brakes and gears should rise together while material and wheel size stay mixed. If the change is a fashion, all four should move in waves.',
    axes:
      'Vertical: share of model-years, in percent, with 0–100 fixed in every panel. Horizontal: model year, 2012–2026.',
    derivation:
      'Each Bike Book model with type bike and propulsion exactly foot-pedal is read. A year is a key in the model years object. Brake class takes one value per model, by priority: hydraulic disc, mechanical disc, rim, other. Rear speeds come from drivetrain strings (12-rear); wheel size from bsd (622 = 700c, 584 = 650b); material from frame.material. Each share divides by the model-years where the field is recorded. The table is data/derived/bike-change.csv.',
    limits:
      'The catalogue mix is not sales. A model-year is not a launch date; Bike Book repeats a specification across a model’s life. Fields are incomplete and each panel has its own denominator. The brake class takes the highest class present. E-bikes are excluded. 2026 is a partial year with a different mix.',
    results: [
      'Disc brakes were 40.6% of models with a brake record in 2012 and 72.3% in 2025; rim brakes fell from 50.2% to 19.8%.',
      'Disc brakes passed rim brakes in 2015.',
      'Carbon frames rose from 19.7% to 31.0%, but aluminium stayed above at 36.5%.',
      'Twelve-speed gears went from 0.0% in 2012 to 27.7% in 2020 and 41.8% in 2025.',
      '650b wheels peaked at 25.1% in 2018 and fell to 16.9% by 2025.',
    ],
    discussion: [
      'Brakes and gears changed together and quickly, which fits a real design shift.',
      'Carbon and wheel size did not follow the same path, so the catalogue did not converge on one bike.',
      'The 2026 rows carry a different mix because the year is partial, which is why the prose stops at 2025.',
      'A missing part is not a rim brake: each share has its own denominator.',
    ],
    conclusion:
      'Between 2012 and 2025 the catalogue moved to disc brakes and 12-speed gears, but not to carbon frames or one wheel size; the modern bike changed in parts, not as a whole.',
  },

  '/charts/price-index/': {
    background:
      'A price median by year mixes the models on sale: the figure can rise because cheap bikes left the catalogue, not because any bike got dearer. Holding the model fixed separates the two.',
    priorArt:
      'CH-030 prices bikes by model year and category, and CH-043 prices groupset series. Neither follows the same model over time, so neither can rule out a change in the mix.',
    gap:
      'No page follows one model group from its first list price to its last. Without that, a rise in the catalogue median cannot be called a price rise.',
    problem:
      'A model group gains and loses models, changes its spec, and can change its name. Each of those can move a price without the bike changing, so the index has to state which groups enter each link.',
    aim:
      'Chain a same-model price index from 2010 to 2026, using only groups priced in both years of each link, and state the matched count and the groups dropped.',
    objectives: [
      'Read every complete pedal bike with a USD list price from 2010 to 2026.',
      'Group models by model_group, falling back to model when the group is empty.',
      'Keep a group only with a priced year in four or more distinct years.',
      'Chain each year’s median matched price change into an index based at 100 in 2010.',
      'State the matched count, the dropped groups and the flat years.',
    ],
    hypothesis:
      'If list prices rose with costs, the chained index should rise across most links. If the catalogue only changed its mix, the chained index should stay near 100.',
    axes:
      'Vertical: price index, 2010 = 100, from 95 to 135. Horizontal: model year, 2010–2026. Dot size is the number of groups priced in both years of that link.',
    derivation:
      'Every Bike Book model with type bike, propulsion exactly foot-pedal and model_configuration complete is read. A group is its model_group, or its model when model_group is empty. For each group and year the median USD list price is taken, after cents are divided by 100, for 2010–2026 and $100–30,000. A group stays only if it has a priced year in four or more distinct years. For each pair of consecutive years, the median price change is taken across the groups priced in both years, and that change is carried into the index. 2010 is 100. The table is data/derived/bike-price-index.csv.',
    limits:
      'A group is a marketing family, not one bike: a renamed model starts a new group, and a group can gain or lose models between years. Only groups priced in both years enter a link, so the matched count moves (51 in 2010, 337 in 2020, 148 in 2025). Prices are USD list prices: no discount, tax or exchange rate. E-bikes and framesets are excluded. 2026 is partial. The median link change is 0.0% because many groups hold a price, so the line is flat after 2022.',
    results: [
      'The index is 127.2 in 2025, a rise of 27.2% on 2010.',
      'The rise is almost all in two links: +6.38% in 2021 and +9.76% in 2022.',
      'The index does not move after 2022: the median change in each later link is 0.0%.',
      'The only median fall is 2015 at −0.80%.',
      '73.7% of the 761 groups are dearer at their last price than at their first.',
    ],
    discussion: [
      'The jump in 2021 and 2022 fits a known period of list-price rises, and it survives holding the model fixed.',
      'The flat years are not a price cut: they say the median group held its price while the catalogue changed around it.',
      'The matched count falls after 2020, so later links rest on fewer groups and carry less weight.',
    ],
    conclusion:
      'The same model costs about 27% more in 2025 than in 2010, and almost all of that rise came in 2021 and 2022; after that the median group held its price.',
  },

  '/charts/ebike-share/': {
    background:
      'Bike Book lists a propulsion field for each model, so the catalogue can say how many models are pedal-driven and how many are electrically assisted. It also records the primary activity, so the change can be split by kind of bike.',
    priorArt:
      'Trade coverage of e-bikes usually reports sales or one launch. The site already charts brakes, gears, materials and wheels (CH-045) but leaves propulsion out, so the catalogue has had no e-bike page.',
    gap:
      'A single e-bike share for the whole catalogue hides where the change happened. The category split is the table a total cannot show.',
    problem:
      'The catalogue is not the market, and a model stays listed for several years. A share can rise because makers add e-bike models, because they drop pedal models, or because the category mix changed. The page must state its denominator and must not read as sales.',
    aim:
      'Count the e-bike share of model-years in every category from 2012 to 2026, and name the category that leads.',
    objectives: [
      'Read every Bike Book model with type bike and a stated propulsion.',
      'Define an e-bike as a model whose propulsion contains pedal-assist, and a pedal bike as exactly foot-pedal.',
      'Count a model once in every year key it lists and map its activity to one of six categories.',
      'Draw one line per category plus an all-bikes line, with 0–100 percent fixed and both axes titled.',
      'Print the 2012, 2019 and 2025 shares and the 2025 e-bike count.',
    ],
    hypothesis:
      'If the motor answers a short trip or a load, city should lead and road should stay low. If it is a general replacement, every category should rise together.',
    axes:
      'Vertical: share of model-years that are e-bikes, in percent, 0–100. Horizontal: model year, 2012–2026. One line per category and a heavier line for all bikes.',
    derivation:
      'Every Bike Book model with type bike is read. An e-bike is a model whose propulsion list contains pedal-assist, with or without throttle; a pedal bike is exactly foot-pedal. Activities are mapped to six categories as scripts/bikebook_ingest.py does. A model counts once in every year key it lists, 2012–2026. Each share is e-bike model-years divided by all model-years in that year and category. The table is data/derived/bike-ebike.csv.',
    limits:
      'The catalogue is what Bike Book recorded, not sales. A model-year is not a launch date, and a long-running model counts in many years. Propulsion is a catalogue field; a blank is excluded, not counted as pedal. The category comes from the maker primary activity. 2026 is partial and carries a different mix. No power, battery, range or price is used.',
    results: [
      'The all-bike share rose from 1.2% in 2012 to 17.3% in 2019 and 33.0% in 2025.',
      'City leads at 49.2% in 2025, against 33.0% for mountain, 30.7% for gravel and 10.4% for road.',
      'BMX is 2.3% and track is zero in 2025.',
      '2,212 e-bike models were listed in 2025.',
      '2026 is partial at 28.7%, so the prose stops at 2025.',
    ],
    discussion: [
      'The city lead fits the short trip, the load and the hill that a motor removes.',
      'Road and BMX stay pedal-driven, so the catalogue did not become electric as a whole.',
      'Gravel and mountain sit near the average, which hides two different uses.',
      'Without sales, the chart describes what makers offer, not what riders buy.',
    ],
    conclusion:
      'One in three bicycle models listed in 2025 was an e-bike, but the change is concentrated in city bikes; road, BMX and track remain pedal-driven.',
  },

  '/charts/price-gap/': {
    background:
      'A bike price rises with many parts at once. Comparing a carbon bike with an aluminium one across the whole catalogue would mix the frame with the groupset, the wheels and the year. Holding the category and the year fixed removes part of that mix.',
    priorArt:
      'CH-030 prices bikes by year and category; CH-043 prices groupset series; CH-046 follows one model over time. None of them compares one feature with its base inside the same category and year.',
    gap:
      'A shopper is told that carbon costs more but not how much more, like for like. A single model pair cannot answer it, and a whole-catalogue average is confounded by spec.',
    problem:
      'The feature is not sold alone. A carbon bike usually also carries a better groupset and dearer wheels, so the gap measures a tier as much as a material. The page must say so and must not call the ratio a feature price.',
    aim:
      'Measure the median price ratio of five features against their base inside a category and model year, and state the cell count and the spread.',
    objectives: [
      'Keep complete pedal bikes with a USD list price from 2010 to 2026 and a mapped category.',
      'Split each category-year cell into has and base for five feature pairs.',
      'Keep a cell only with at least 5 models on each side.',
      'Take the median price ratio inside each cell, then the median and quartiles across cells.',
      'State that this is a catalogue contrast, not a causal effect.',
    ],
    hypothesis:
      'If a feature marks a tier rather than a part, the carbon, 12-speed and disc gaps should all be large and similar, and the wheel-size gap should be small.',
    axes:
      'Vertical: five features. Horizontal: price ratio of the feature against its base, in percent on a log scale from 80 to 1,000, where 100 means no difference. Bar = 25th to 75th percentile; line = median.',
    derivation:
      'Every Bike Book model with type bike, propulsion exactly foot-pedal and model_configuration complete is read. A model-year enters with a USD list price from 2010 to 2026 between $100 and $30,000 and a mapped category. For each feature, each category-year cell is split into has and base; a cell stays only with 5 or more models on each side. The ratio is the cell median of the has side divided by the cell median of the base side, times 100. The feature row is the median ratio across its cells with p25 and p75. The table is data/derived/bike-price-gap.csv.',
    limits:
      'A catalogue contrast, not a causal effect: the feature travels with other parts, so a carbon bike is usually also better equipped. A cell median rests on at least 5 models a side, and the disc interval is wide (p25 213%, p75 917%). USD list prices only, no discounts or exchange rates. E-bikes, framesets and non-USD prices are excluded. 2026 is partial.',
    results: [
      'Carbon frame against aluminium: 345.5% (p25–p75 281.6–420.6) over 57 cells.',
      'Twelve speeds against eleven or fewer: 328.7% (252.2–721.8) over 28 cells.',
      'Hydraulic disc against rim: 288.5% (213.0–916.9) over 63 cells.',
      'Electronic groupset against mechanical: 284.4% (245.0–315.0) over 37 cells.',
      '700c against 650b: 110.2% (90.5–166.7) over 35 cells.',
    ],
    discussion: [
      'The first four gaps are large and close together, which fits a tier rather than four independent parts.',
      'The wheel-size gap is small, so 650b is not a cheaper class of bike in this catalogue.',
      'The wide disc interval says the disc label covers very different bikes, from cheap city models to race machines.',
      'Without spec controls, no part of the gap can be assigned to the feature alone.',
    ],
    conclusion:
      'Inside the same category and year, a carbon, 12-speed, disc or electronic bike costs about three times its base; a 650b bike costs about the same as a 700c one. The feature marks a tier, not a price.',
  },

  '/charts/cycle-junction-vehicle/': {
    background:
      'Two questions about a hurt cyclist are usually asked apart: where the collision happened, and what it happened with. STATS19 codes both for the same casualty, so the pair can be counted together.',
    priorArt:
      'The junction chart (CH-039) counts casualties by junction type; the other-vehicle chart (CH-035) counts them by the vehicle involved. Both use the 2023 casualty and collision tables under the Open Government Licence.',
    gap:
      'A vehicle total hides where the vehicle is met. A junction total hides what the cyclist collided with. The cross-tab is the table neither page can show alone.',
    problem:
      'A car is the commonest vehicle on every road, so a high car share is expected. The chart has to show the differences between junctions without reading a common vehicle as a dangerous one.',
    aim:
      'Count the other vehicle inside each junction type, as shares of that junction type, and state the small cells.',
    objectives: [
      'Join each casualty to its collision for the junction type and to the other vehicle rows for the vehicle.',
      'Group vehicles with the same codes as DT-043, never counting a pedal cycle as the other vehicle.',
      'Draw a 10 x 7 grid of shares, each row adding to 100%, with the row total printed.',
    ],
    hypothesis:
      'If junction design changes the traffic mix, the heavy-vehicle and motorcycle shares should differ across junction types even where the car share is similar.',
    axes:
      'Vertical: the ten DfT junction types, ordered by casualty count. Horizontal: the other vehicle in the collision, in seven groups. Cell values are percent of that junction type.',
    derivation:
      'Pedal-cycle casualties (casualty_type 1) are joined to their collision on collision_index for junction_detail_historic, and to vehicle rows on collision_index and vehicle_reference. Other vehicles exclude pedal cycles and the casualty’s own vehicle. Two or more other vehicles are their own group. The table is data/derived/cycling-junction-vehicle.csv.',
    limits:
      'No exposure: no traffic count, distance or junction inventory is held, so shares describe casualties, not risk. Small cells: the slip road has 98 casualties. Junction and vehicle are police-coded, and unknown junction holds 318 self-reported casualties.',
    results: [
      'Car or taxi is 87.3% at mini-roundabouts, 86.6% at roundabouts and 71.4% away from a junction.',
      'Van or lorry peaks at 12.6% at junctions of more than four arms.',
      'No motor vehicle is 9.6% away from a junction and 1.9% at a roundabout.',
      'All 14,999 casualties carry a junction code and a vehicle row.',
    ],
    discussion: [
      'The car dominates everywhere, so the informative part is the second and third vehicles, not the first.',
      'The heavy-vehicle peak at multi-arm junctions fits longer turning movements, but the table cannot test that.',
      'Without exposure, a high car share may be a common vehicle rather than a dangerous one.',
    ],
    conclusion:
      'The car is the other vehicle in seven to nine of every ten hurt cyclists at almost every junction; vans and lorries are most present at junctions of more than four arms.',
  },

  '/charts/article-length/': {
    background:
      'The size of an article is a rough measure of how much work went into it. A census of the cycling categories can show whether the record is mostly short stubs or long tables.',
    priorArt:
      'The Wikipedia cycling census holds 7,304 articles, their categories and their wikitext byte lengths. The corpus-shape page uses the same table for its concentration curve.',
    gap:
      'A cumulative curve shows concentration, but not the common article. The median and the size bins answer a different question: what a typical page looks like.',
    problem:
      'Wikitext bytes count templates, links and tables as well as prose. A long table can look like a long article.',
    aim: 'Describe the distribution of article sizes and name the longest page, with the limit stated.',
    objectives: [
      'Read every article in the census.',
      'Bin the wikitext bytes into seven half-open ranges.',
      'Report the median, the longest page and the list share.',
    ],
    hypothesis:
      'If the record is built from stubs, most articles should sit under 8 KB, with a small tail of large tables and lists.',
    axes: 'Vertical: number of articles. Horizontal: wikitext size in bytes, in seven half-open bins from under 2 KB to 64 KB and above.',
    derivation:
      'Each article carries the byte length from prop=info. The page bins those lengths and compares them with the census total. No article text is read.',
    limits:
      'Bytes are not words, and wikitext includes templates and tables. The 1,200-category cap makes the census a floor, not a complete count of cycling articles.',
    results: [
      'The median article is 5,067 wikitext bytes.',
      'The longest page is the 2026 UCI Mountain Bike season table at 466,621 bytes.',
      '214 pages are lists by title; size says nothing about quality or readership.',
    ],
    discussion: [
      'The short median fits a record built from team and race stubs.',
      'The long tail is mostly tables and lists, so a byte count is not a proxy for prose length.',
    ],
    conclusion:
      'Most cycling articles are short. The largest pages are tables, not essays, and the census is a floor.',
  },

  '/charts/bike-value/': {
    background:
      'A bicycle is traded by weight and by value, and the two do not move together. The customs record gives both for the same shipment, so a value per kilogram can be read directly.',
    priorArt:
      'UN Comtrade publishes HS 8712 exports with value and net weight for each reporter. The trade page uses the same table for the balance of trade; it does not divide one by the other.',
    gap:
      'A total export value says how large a trade is, not what a kilogram of it is worth. The ratio separates a high-value export mix from a high-volume one.',
    problem:
      'The ratio mixes complete bikes, frames and parts, and it is distorted by re-exports and transfer pricing. It is not a retail price.',
    aim: 'Measure the export value per kilogram of HS 8712 for every reporter that carries both value and weight, and name the highest and lowest.',
    objectives: [
      'Read the 37 reporters in the 2023 Comtrade table.',
      'Keep the 32 that carry both export value and net weight.',
      'Divide value by weight and rank the reporters.',
      'Draw the 15 highest with the median of all 32.',
    ],
    hypothesis:
      'If export mix drives the ratio, high-income producers should sit above the median and the largest volume exporter should sit below it.',
    axes: 'Vertical: reporter. Horizontal: export value per kilogram in USD, from 0 to 90. The dashed line is the median of the 32 reporters with both fields.',
    derivation:
      'Export value in USD is divided by export net weight in kilograms for HS 8712 in 2023. The table is data/derived/bike-trade.csv. The median uses all 32 values; the bars show the 15 highest. No adjustment is made for re-exports or transfer pricing.',
    limits:
      'HS 8712 covers complete bicycles, frames and some parts, so a kilogram is not one product. Entry ports and re-exports distort the ranking. Five of the 37 reporters lack a value or a weight. The table is not a world total.',
    results: [
      'The median export value is $22.81 per kilogram across 32 reporters.',
      'Germany is highest at $82.23 per kilogram; Malta is lowest at $4.37.',
      'China is the largest exporter by weight but sits near the bottom of the value ranking.',
      'Taiwan is second on value per kilogram, after Germany.',
    ],
    discussion: [
      'The gap between Germany and China is a mix effect: high-value machines versus high-volume, lower-price ones.',
      'A value per kilogram cannot separate a cheap complete bike from an expensive frame, and it says nothing about quality.',
      'The ratio is useful for trade structure, not for what a rider pays.',
    ],
    conclusion:
      'A kilogram of exported bicycle is worth about $23 at the median, but the range from $4.37 to $82.23 shows that the export mix, not weight alone, sets the value.',
  },

  '/charts/bike-firms/': {
    background:
      'A manufacturing sector can be many small firms or a few large plants. The count of enterprises and the count of employees answer different questions, and a table with both can show the difference.',
    priorArt:
      'Eurostat structural business statistics publish enterprises, persons employed and turnover for NACE C30.92. The industry page uses the same table for turnover and turnover per person; it does not draw the firm count.',
    gap:
      'A turnover total says how large the sector is, not how many firms carry it. The enterprise count is in the table but is rarely drawn beside employment.',
    problem:
      'Enterprises are legal units, not sites, and employment is persons, not full-time equivalents. The ten countries with a 2023 split are not the whole EU27.',
    aim: 'Measure the number of enterprises and employees in bicycle manufacturing for the countries that report a 2023 split, and place the EU27 total beside them.',
    objectives: [
      'Filter the Eurostat table to 2023.',
      'Keep the ten countries and the EU27 total.',
      'Plot enterprises against employees, with turnover as circle area.',
      'Name the country with the most firms and the one with the most employees.',
    ],
    hypothesis:
      'If firm size differs across countries, the country with the most enterprises should not be the country with the most employees.',
    axes: 'Horizontal: enterprises, 0–700. Vertical: people employed, 0–8,500. Circle area: turnover in millions of euros. The EU27 total is not plotted.',
    derivation:
      'The 2023 rows are filtered from DT-041 into DT-100. Ten countries carry a split; the EU27_2020 row is the total. The scatter uses enterprises and employed; circle area is turnover in millions of euros. No value is modelled.',
    limits:
      'NACE C30.92 includes invalid carriages. Enterprises are legal units, not sites; employment is persons, not full-time equivalents. The EU27 total includes countries not shown. 2023 data may be provisional.',
    results: [
      'The EU27 total is 2,440 enterprises and 38,029 people employed.',
      'EU27 turnover is €10,700 million and value added is €2,320 million.',
      'Czechia has the most enterprises; Germany has the most employees.',
      'Ten countries report a 2023 split; the EU27 total is larger than their sum.',
    ],
    discussion: [
      'The firm count and the job count peak in different countries, so a policy aimed at “the industry” needs to say which measure it means.',
      'A country with many small firms can have fewer jobs than a country with a few large plants.',
      'The table has money and people, not units, so it cannot say how many bicycles are made.',
    ],
    conclusion:
      'The EU27 bicycle sector is 2,440 firms and 38,029 jobs, but the firms are concentrated in Czechia and the jobs in Germany.',
  },

  '/charts/bike-gears/': {
    background:
      'The rear cassette is the part of a drivetrain that most riders count when they say how many gears a bike has. The Bike Book records it as a drivetrain item, so the catalogue can be counted by category.',
    priorArt:
      'The change page tracks the share of models with twelve-speed gears. The weight and price pages use the same catalogue but do not count the cassette.',
    gap:
      'A share of twelve-speed models says how the top end moved, not what a typical bike in each category carries. The median and the interquartile range answer that.',
    problem:
      'A rear cog count is not the number of gear combinations, and an internal-gear hub has no cassette. The catalogue also counts models, not sales.',
    aim: 'Measure the median rear cog count and its interquartile range for each bike category, and state what the count leaves out.',
    objectives: [
      'Read every complete pedal model in the Bike Book.',
      'Take the last rear cog count from the drivetrain list.',
      'Group the counts by category and require at least 30 models.',
      'Draw the median and the interquartile range.',
    ],
    hypothesis:
      'If the cassette follows the category, road, gravel and mountain bikes should sit near eleven cogs, city bikes lower, and BMX and track at one.',
    axes: 'Vertical: category. Horizontal: rear cogs, 0–13. The bar is the median; the thin line is the interquartile range.',
    derivation:
      'One rear cog count per complete pedal model, taken from the last drivetrain item like 11-rear. A model is counted if any model year is 2012–2026. The table is data/derived/bike-gears.csv; a category needs at least 30 models.',
    limits:
      'A rear cog count is not the number of gear combinations. Internal-gear hubs are not counted, so a city bike with a hub can look like a single-speed. The table counts models, not sales, and e-bikes are excluded.',
    results: [
      'Road, gravel and mountain bikes each have a median of 11 rear cogs.',
      'The median across the six categories is 9 rear cogs.',
      'BMX and track have a median of 1 rear cog.',
      'The six categories cover almost forty thousand complete pedal models.',
    ],
    discussion: [
      'The three sport categories have the same median, so the cassette does not separate them.',
      'City bikes look low because many use an internal-gear hub, which the table does not count.',
      'A model count is not a sales count, and a single-speed can be a design choice, not a cheap build.',
    ],
    conclusion:
      'Most sport bikes carry eleven rear cogs, city bikes sit lower, and BMX and track are single-speed; the count is a cassette, not a gear combination.',
  },

  '/charts/ebike-value/': {
    background:
      'An e-bike carries a motor and a battery, so it is heavier than a pedal bike. A price per kilogram can fall when the weight rises, even if the price per bike also rises.',
    priorArt:
      'The e-bike share page counts e-bike model-years. The weight and price pages use the same catalogue but exclude e-bikes, so the two kinds have not been compared on one scale.',
    gap:
      'A sticker price says what a bike costs, not what a kilogram of it costs. The catalogue has both price and weight, so the two rankings can be separated.',
    problem:
      'Price is an original MSRP, not a retail price, and weight is a maker figure. The two groups also have different category mixes.',
    aim: 'Compare the median price per kilogram of e-bikes and pedal bikes, and state why the ranking can differ from the sticker price.',
    objectives: [
      'Read every complete bike with a USD price and a published weight.',
      'Split the models into pedal and e-bike by propulsion.',
      'Divide price by weight for each model-year.',
      'Compare the medians by category and state the weight effect.',
    ],
    hypothesis:
      'If the battery and motor add more weight than price, e-bikes should cost less per kilogram but more per bike.',
    axes: 'Vertical: category and kind. Horizontal: median price per kilogram in USD, 0–360. Pedal and e-bike bars sit side by side.',
    derivation:
      'One price per kilogram per model-year: original MSRP in USD divided by the median total weight across sizes. USD only, 2015–2026, 100–30,000 USD, 4–40 kg. A group needs at least 30 model-years. The table is data/derived/bike-ebike-value.csv.',
    limits:
      'Price is an original MSRP, not a retail price. Weight is the maker’s total weight at a size, not a measured build. The catalogue counts models, not sales, and the category mix differs between the two groups.',
    results: [
      'The median e-bike is $78.39 per kilogram; the median pedal bike is $133.28.',
      'The median e-bike weighs 26.70 kg; the median pedal bike weighs 12.42 kg.',
      'The median e-bike costs $2,199; the median pedal bike costs $1,500.',
      'The e-bike bar is lower in every category with enough models to compare.',
    ],
    discussion: [
      'The weight effect is large enough to reverse the sticker-price ranking.',
      'A lower price per kilogram is not a better bike: it is a heavier bike with a motor and a battery.',
      'The category mix differs, so the all-bike comparison is a summary, not a like-for-like test.',
    ],
    conclusion:
      'E-bikes cost more per bike but less per kilogram, because the battery and motor add more weight than price.',
  },

  '/charts/gravel-tour/': {
    background:
      'A phrase can enter printed English long after the thing it names. Two Ngram series separate a new cycling phrase from a race name that has been printed for more than a century.',
    priorArt:
      'The word-history page uses the same English 2019 corpus for seven single words. It does not include a phrase, and it cannot show a term that is absent for most of the century.',
    gap:
      'A single word and a phrase behave differently in the corpus. “Gravel bike” can be absent for decades and then appear; “Tour de France” is a long, continuous series.',
    problem:
      'The two series have very different sizes, so one shared vertical axis would hide the gravel line. The page uses two panels and says so.',
    aim: 'Measure when “gravel bike” enters printed English and compare its scale with “Tour de France”, with both series on stated axes.',
    objectives: [
      'Freeze the two terms before the fetch.',
      'Fetch both in one request from the English 2019 corpus.',
      'Use only the case-insensitive (All) series.',
      'Draw two panels with separate vertical scales.',
    ],
    hypothesis:
      'If gravel is a recent category, its phrase should barely register before 2010; if the Tour is a long-run event, its name should be present across the century.',
    axes: 'Horizontal: year, 1900–2019. Vertical, top panel: gravel bike appearances per million words, 0–0.002. Vertical, bottom panel: Tour de France appearances per million words, 0–0.5.',
    derivation:
      'One request for both terms, English 2019 corpus, case-insensitive, smoothing 0. The value is appearances per million words. The table is data/derived/ngram-gravel-tour.csv.',
    limits:
      'Printed books only, and only those Google scanned. The corpus composition changes over 120 years.',
    results: [
      '“Gravel bike” first appears in 1978 but stays below 0.0004 per million before 2010, then peaks in 2017.',
      '“Tour de France” is present across the corpus and peaks in 2011.',
      'The Tour peak is 0.446 per million words.',
      'The gravel peak is less than two thousandths of a per-million share.',
    ],
    discussion: [
      'The gravel phrase arrives with the modern category, not with the first ride on a gravel road.',
      'The Tour name is a long series because the race and its coverage are both old.',
      'A phrase count cannot say who used the word or whether the book was about cycling.',
    ],
    conclusion:
      '“Gravel bike” barely registers before 2010 and peaks in 2017, while “Tour de France” is present across the whole 1900–2019 corpus.',
  },

  '/charts/cycling-languages/': {
    background:
      'Wikipedia exists in hundreds of languages, and each edition decides whom to give a biography. Counting cyclist biographies by language shows where the written record is deepest.',
    priorArt:
      'The corpus-shape page counts English cycling articles. The pageviews page counts readers of three race pages. Neither compares language editions.',
    gap:
      'A single-language census cannot say whether English is unusual. A cross-language count of one clear item type can.',
    problem:
      '“Cycling articles” is not a comparable category across languages. A biography of a cyclist is a clear item with a Wikidata occupation statement.',
    aim: 'Count Wikipedia articles about people with occupation cyclist in each language edition, and name the largest editions.',
    objectives: [
      'Query Wikidata for items with occupation cyclist and a Wikipedia sitelink.',
      'Count distinct items by language edition.',
      'Exclude Commons, which is not a language edition.',
      'Draw the 12 largest editions and state the full table size.',
    ],
    hypothesis:
      'If biography writing follows the sport’s heartlands, English, French and German should lead, with Dutch and Italian close.',
    axes: 'Vertical: language edition. Horizontal: articles about cyclists, 0–19,000. The 12 largest editions are drawn; the table has 25.',
    derivation:
      'One Wikidata Query Service query counts distinct items with occupation cyclist (Q2309784) and a sitelink in each *.wikipedia.org edition. The table is data/derived/wikipedia-cyclists-by-language.csv.',
    limits:
      'Biographies only, not all cycling articles. A cyclist with no Wikidata occupation statement is missed. Commons is excluded. The count says nothing about readership or quality.',
    results: [
      'English has the most cyclist biographies, with 18,315.',
      'The median edition has 3,855 articles; the smallest has 817.',
      'French and German are close behind English.',
      'The table covers 25 language editions.',
    ],
    discussion: [
      'The top three are within a few thousand articles, so a single biography project can change the order.',
      'A language with a strong cycling press but few biographies will look small.',
      'The count is a record of who has a page, not of who reads it.',
    ],
    conclusion:
      'English leads the count of cyclist biographies, but French and German are close; the measure is biographies, not all cycling writing.',
  },

  '/charts/rider-pageviews/': {
    background:
      'A Tour winner’s Wikipedia page is read for many reasons: a new title, a doping case, a anniversary or a single stage. One year of pageviews shows which names attract readers.',
    priorArt:
      'The pageviews page counts three race pages by month. It does not compare riders, because it has no rider list.',
    gap:
      'A rider list with stable page titles can be joined to the pageview API. The Tour winners are a closed, well-defined list.',
    problem:
      'Pageviews are not importance, and a current champion can dominate because of news. The sample must be stated and the year fixed.',
    aim: 'Measure 2025 English Wikipedia pageviews for every unique Tour de France winner with a page, and rank the top 15.',
    objectives: [
      'Read the 98 Tour winner rows and deduplicate by rider.',
      'Fetch monthly pageviews for each unique winner for 2025.',
      'Sum the months and keep the page title.',
      'Draw the 15 largest totals and state the full sample.',
    ],
    hypothesis:
      'If recency drives reading, the current champion should lead; if history drives it, Merckx should lead.',
    axes: 'Vertical: rider. Horizontal: 2025 English Wikipedia pageviews, 0–1.3 million. The 15 largest are drawn; the table has 57 unique winners.',
    derivation:
      'One Wikimedia REST per-article request per winner, en.wikipedia, all-access, user agent, monthly 2025-01-01 to 2025-12-31. A winner with several titles keeps the same page total and a win count. The table is data/derived/pageviews-tour-winners.csv.',
    limits:
      'English Wikipedia only, one year. Pageviews can spike for news outside the sport. The sample is Tour winners, not all riders. A rider with no page is absent.',
    results: [
      'Tadej Pogačar leads with 1,262,694 views in 2025.',
      'The median winner has 12,434 views.',
      'Jonas Vingegaard and Eddy Merckx follow Pogačar.',
      'The table has 57 unique winners from 98 winner rows.',
    ],
    discussion: [
      'The current champion leads by a wide margin, which fits a recency effect.',
      'Merckx is still near the top, so history also carries readers.',
      'A pageview is not a vote on importance, and English is one language among many.',
    ],
    conclusion:
      'Pogačar is the most-read Tour winner in English Wikipedia in 2025, well ahead of the next names.',
  },

  '/charts/women-peloton/': {
    background:
      'The share of women in a peloton can be measured from the whole field or from the riders entering it. The first-season cohort is a leading sign.',
    priorArt:
      'The rider-career page measures how long riders stay. It does not split the entrants by gender. The UCI coverage table counts women’s ranked rows, not new riders.',
    gap:
      'A share of results is not a share of people. A first-season cohort gives one person one count.',
    problem:
      'A rider can enter the table, leave and return. The first season is the only entry point used here, and a rider with no result in a season is not counted.',
    aim: 'Measure the share of new ranked road riders who are women in each season from 2010 to 2020.',
    objectives: [
      'Read the rider-career table.',
      'Take the first season for each rider.',
      'Count men and women in each first-season cohort.',
      'Draw the share and state the cohort limit.',
    ],
    hypothesis:
      'If women’s road racing grew, the share of new entrants who are women should rise across the decade.',
    axes: 'Vertical: women as a share of new ranked riders, 0–30%. Horizontal: first season, 2010–2020.',
    derivation:
      'A rider enters once, in the first season they appear in the ranked road table. The share is women divided by men plus women in that cohort. The table is data/derived/rider-gender-share.csv.',
    limits:
      'A cohort, not the whole peloton. Ranked riders, not federation registrations. A rider with no result in a season is not counted. The source ends in 2020.',
    results: [
      'The share rose from 9.79% in 2010 to a peak of 27.13% in 2016.',
      'The median season is 19.65%.',
      'The 2020 cohort is 26.98% women.',
      'The series covers 11 seasons.',
    ],
    discussion: [
      'A rising share of new entrants is a leading sign for the field.',
      'The 2017 dip follows a large intake of new men, so the share can move without a fall in the number of women.',
      'The cohort leaves out everyone who entered before 2010.',
    ],
    conclusion:
      'Women are a rising share of new ranked riders, from about a tenth in 2010 to about a quarter in 2020.',
  },

  '/charts/women-suppliers/': {
    background:
      'A women’s WorldTeam needs a kit supplier as much as a men’s team does. The supplier table gives one clothing provider per team, so the tier counts can be compared directly.',
    priorArt:
      'The kit atlas counts team-seasons and colours. It does not compare the men’s and women’s tiers by supplier count.',
    gap:
      'A claim that women’s teams get fewer suppliers is testable with the tier table, if the table is complete for both tiers.',
    problem:
      'The table records one kit supplier per team, not every sponsor. It cannot measure the total sponsor roster. It can measure how many teams share a supplier.',
    aim: 'Compare the number of teams and distinct kit suppliers in the men’s and women’s WorldTeam tiers.',
    objectives: [
      'Read the kit supplier table.',
      'Keep the two WorldTeam tiers.',
      'Count teams and distinct suppliers.',
      'State that one supplier per team is a source limit.',
    ],
    hypothesis:
      'If women’s teams get fewer suppliers, the women’s tier should have a lower supplier count per team, not only fewer teams.',
    axes: 'Vertical: count. Horizontal: tier, with teams and suppliers side by side. The two tiers are men and women.',
    derivation:
      'The source table gives one kit supplier per team. Teams and distinct suppliers are counted in each tier; teams per supplier divides one by the other. The table is data/derived/kit-supplier-tiers.csv.',
    limits:
      'Kit suppliers only, not all sponsors. One supplier per team means a team cannot have fewer than one. The tier list is a 2026 snapshot.',
    results: [
      'The women’s tier has 14 teams and 13 suppliers.',
      'The men’s tier has 18 teams and 16 suppliers.',
      'Women’s teams do not get fewer kit suppliers per team.',
      'The difference is small because most suppliers serve one team.',
    ],
    discussion: [
      'The women’s tier is slightly less concentrated, with more suppliers per team.',
      'A raw supplier count is not a like-for-like score because the tiers have different sizes.',
      'The table cannot say what a team is paid or how long a deal lasts.',
    ],
    conclusion:
      'Women’s WorldTeams do not get fewer kit suppliers; they have slightly more suppliers per team than the men’s tier.',
  },

  '/charts/word-history/': {
    background:
      'A word for a machine, a person and an activity can be counted in printed books. Google Books Ngram gives each one as a share of all the words printed in a year, so a rise is a rise in the writing, not only in the number of books.',
    priorArt:
      'The Ngram corpus has been used for culturomics since 2010. Public commentary often names the moment a short word replaced a long one, but rarely states the year, the corpus or smoothing.',
    gap:
      'Cycling words are usually discussed anecdotally. A frozen list with a stated corpus, case rule and smoothing, drawn with the crossing points named, is missing.',
    problem:
      'A term list chosen after looking at the lines can always support a story. The list, corpus and settings must be fixed before the fetch, and the crossings must be read from the numbers.',
    aim:
      'Measure when bike replaced bicycle, cyclist replaced bicyclist and velocipede left the record, from one corpus and one request.',
    objectives: [
      'Freeze seven terms and the settings in docs/analysis/ngram-terms.md before the fetch.',
      'Fetch all terms in one request so the corpus total is the same for each.',
      'Plot the machine words and the person/activity words on separate panels with stated scales.',
      'Name the crossing years from the series, not from memory.',
    ],
    hypothesis:
      'If the short word replaced the long one in speech first, bike should pass bicycle after cyclist passes bicyclist.',
    axes:
      'Vertical: appearances per million words, 0–12 in the machine panel and 0–6 in the person/activity panel. Horizontal: year, 1900–2019.',
    derivation:
      'One request to the Ngram JSON endpoint for all seven terms, corpus en-2019, case-insensitive, smoothing 0. The (All) series sums the capitalisation variants; the value is multiplied by one million. A crossing is the first year of the final run above the other series. The table is data/derived/ngram-cycling.csv.',
    limits:
      'Books only, and only those Google scanned. The corpus composition changes over 120 years. A term needs 40 books in a year to register. The two panels use different scales. A share can fall while the total count rises.',
    results: [
      'Bike rises from 0.22 to 9.80 per million words and passes bicycle in 2003.',
      'Cyclist passes bicyclist in 1978, twenty-five years earlier.',
      'Bicycle is at its peak in 1900 (7.72) and ends at 4.90; velocipede ends at 0.05.',
      'Bicycling peaks in 1994 at 0.83 and ends at 0.34.',
    ],
    discussion: [
      'The person changed before the machine word, which fits a spoken short form reaching print late.',
      'The corpus cannot say why a writer chose a word, and the mix of published subjects moves every share.',
      'The crossing years are facts about this corpus, not about the language as a whole.',
    ],
    conclusion:
      'In printed English, cyclist overtook bicyclist in 1978 and bike overtook bicycle in 2003; the long machine word has lost share since 1900.',
  },

  '/charts/cycle-junction/': {
    background:
      'Every STATS19 collision is coded with the kind of junction it happened at. Counting those codes beside the injury outcome separates two questions that are usually mixed: where cyclists are hurt, and how badly.',
    priorArt:
      'The DfT publishes the collision table under the Open Government Licence, and its data guide defines the junction codes. The rOpenSci stats19 package documents that the newer junction_detail field folds roundabouts, mini-roundabouts and slip roads into code 0.',
    gap:
      'Junction counts are published as collision totals, not as pedal-cycle casualty counts with a severity split, and the two junction fields are easy to confuse. A chart that uses the wrong field moves about a fifth of the junctions into the non-junction group.',
    problem:
      'A junction type can lead on frequency because Britain has many of them, or on severity because of the traffic that uses them. One count cannot separate the two.',
    aim:
      'Count pedal-cycle casualties by junction type, show the severity split, and state the share killed or seriously injured for each type without claiming a risk rate.',
    objectives: [
      'Join every 2023 pedal-cycle casualty to its collision and read junction_detail_historic.',
      'Split each junction type into fatal, serious and slight.',
      'Draw counts and the killed-or-seriously-injured share side by side on one shared label axis.',
      'State that no exposure denominator is held.',
    ],
    hypothesis:
      'If the junction type shapes the injury, the serious share should differ across types even where the counts are similar. If it only shapes the frequency, the shares should be flat.',
    axes:
      'Vertical: the ten DfT junction types, ordered by casualty count. Left panel: number of pedal-cycle casualties, split by severity. Right panel: share killed or seriously injured, in percent, with the overall share marked.',
    derivation:
      'Pedal-cycle casualties are casualty_type 1; each is joined to its collision on collision_index. Junction type is junction_detail_historic, which keeps the 2011 codes to 2023. Killed or seriously injured is fatal plus serious, divided by casualties for that type. The table is data/derived/cycling-junction.csv.',
    limits:
      'No traffic count, distance ridden or junction inventory is held, so the chart cannot rank risk. The slip road rests on 98 casualties. Slight injuries are the least reported, so every share is high. The non-junction group hides the road class and speed limit.',
    results: [
      'T or staggered junctions hold 5,476 casualties (36.5%) with 23.5% killed or seriously injured.',
      'Away from a junction, 3,967 casualties (26.4%) carry a 29.6% serious share.',
      'The slip road has the highest serious share at 34.7% on only 98 casualties; private drives are lowest at 19.6%.',
      'Across all 14,999 casualties the serious share is 24.9%.',
    ],
    discussion: [
      'Frequency and severity disagree, and the disagreement is the finding: the T-junction is common, the slip road and the open road are severe.',
      'The slip-road result is fragile because its base is small, which is why the value is printed beside the dot.',
      'Without exposure, the chart describes the record, not the road network.',
    ],
    conclusion:
      'Most hurt cyclists are recorded at T-junctions; the highest share killed or seriously injured is on slip roads and away from junctions, and the chart cannot say which is more dangerous per cyclist.',
  },

  '/charts/race-weather/': {
    background:
      'Weather is the most quoted excuse in cycling and the least measured. A race-day figure needs a date, a place and a source, and the open archive now supplies all three for the one-day races whose result date is known.',
    priorArt:
      'Open-Meteo re-publishes the ERA5 reanalysis as a free archive under CC BY 4.0. The pro race corpus holds 8,094 editions with a winning time, and the route census holds a centroid for 8,092 routes.',
    gap:
      'Race reports describe the weather in words. A joined table that puts a wind speed, a rain total and a temperature beside every winning time across seven seasons is rare, and the within-race comparison has not been drawn.',
    problem:
      'A raw speed-against-weather scatter mixes flat races in wind with hilly races in sun. The weather effect is small, so the design has to compare each edition with the same race before any slope is read.',
    aim:
      'Measure whether the day’s wind and rain move an edition away from its own race’s median winning speed, and state the size of that move against the ordinary year-to-year spread.',
    objectives: [
      'Join every one-day edition with a date, a route centroid and a winner time to the archive for that point and day.',
      'Compare each edition with the median speed of the same race name across its editions.',
      'Draw 67 races with five or more editions, splitting wet from dry days and cutting the wind into fifths.',
      'Report the correlation, the median absolute change and the limits of one grid point on one day.',
    ],
    hypothesis:
      'If wind and rain decide races, the windier and wetter fifths should sit clearly below the race median, and the correlation should be well away from zero.',
    axes:
      'Vertical: the edition’s winning speed minus its race’s median, as a share of that median, in percent. Horizontal: the daily maximum wind speed at the route centroid in km/h. Wet days are drawn in cyan, dry days in purple.',
    derivation:
      'One request per edition to the Open-Meteo archive: the DT-016 route centroid, the DT-018 result date, UTC. Speed is as-ran distance over winner time; the race median is taken over that race’s published editions; the change is (speed − median) ÷ median. Wind fifths are cut at 10.1, 14.1, 18.2 and 23.4 km/h. The table is data/derived/race-weather.csv, built by scripts/race_weather.py.',
    limits:
      'The weather is one reanalysis grid cell of roughly 9–25 km for a whole calendar day, not the race hour and not the course. Wet is 1 mm or more on that cell. Stage races are excluded, the field changes every year, and 8 rows with an impossible winning average (outside 20–60 km/h) are rejected rather than clipped.',
    results: [
      '377 editions of 67 races are drawn from a table of 1,655 one-day editions, 2017–2023.',
      'The calm fifth of days sits at 0.0% against the race median; the windiest fifth sits at −0.4%.',
      'Wet days (131 editions) sit at −0.2%, dry days (246) at 0.0%. The wind correlation is −0.145.',
      'Half of the editions finish within 1.85% of their race median, and one in ten is more than 6.24% away.',
    ],
    discussion: [
      'The within-race spread is the finding: the weather moves the median by about one percentage point, while an ordinary edition sits about two percent away.',
      'A small negative correlation is consistent with wind costing time, but one grid point and one daily maximum cannot separate a headwind from a crosswind or a wet descent from a wet sprint.',
      'The design cannot rule out that a wet edition was also ridden more cautiously, which is a behaviour and not a weather effect.',
    ],
    conclusion:
      'Rain and wind are visible in the record and small: the windiest days cost the winner about half a percent, less than the normal spread between editions of the same race.',
  },

  '/charts/dnf-hazard/': {
    background:
      'A race result lists who finished. It can also list who did not, and the gap between starters and finishers is the closest thing road racing has to a hazard rate. The UCI Competition API publishes an explicit finish mark beside each rider, from the 2024 season onward.',
    priorArt:
      'The UCI results deposit for 2010–2020 holds ranked finishers only: a non-finisher is simply absent, so the DNF hazard study carried a written disposition instead of a chart. The 2024–2026 seasons publish DNF, DNS, OTL, ABD, DSQ, LAP and OVL marks per rider.',
    gap:
      'No open UCI table previously held starters and non-finishers together for road races, so the share of starters who abandon could not be counted without a guess.',
    problem:
      'A one-day race and a stage of a stage race are both individual road races, but only one offers another day. A pooled finish share mixes the two formats.',
    aim:
      'Count the share of starters who did not finish in UCI individual road races by result list, 2024–2026, and compare one-day races with stages of stage races.',
    objectives: [
      'Keep one main result list per race: Stage Classification for a stage and General Classification for a one-day race.',
      'Exclude DNS rows, count starters without a place as non-finishers, and record each failure mark.',
      'Compare the distribution across 1,990 one-day races and 2,951 stages.',
      'Check that the gap holds in each season and in the UCI WorldTour.',
    ],
    hypothesis:
      'If the format matters, one-day races should lose a much larger share of starters than stages, and the gap should persist across seasons and classes.',
    axes:
      'Vertical: result lists per panel, separate scales. Horizontal: share of starters who did not finish, in 5-point bins. Top: one-day races; bottom: stages.',
    derivation:
      'From DS-031 (UCI Competition API placements). Starters = rows minus DNS; finishers = numeric place with no failure mark (DNF, OTL, ABD, DSQ, LAP, OVL). Lists under 10 starters dropped. Table DT-110 (`scripts/uci_dnf.py`): 4,941 lists, 521,122 starters, 76,340 non-finishers.',
    limits:
      'Three seasons only (2024–2026); the earlier deposit has no DNF mark, so no trend before 2024. UCI individual road races only. Ranked rows marked DNF count as non-finishers, as do 364 starters with no place and no mark.',
    results: [
      '4,941 result lists (1,990 one-day, 2,951 stages): 521,122 starters, 76,340 non-finishers (14.65%).',
      'One-day races lost 33.9% of starters (median race 28.2%); stages lost 4.6% (median stage 2.3%).',
      'The gap held in each season (one-day 33.3–34.9%, stages 4.5–4.7%) and in the WorldTour: 30.8% against 1.8%.',
      'DNF was the commonest mark (70,373 of 76,340); 3,760 were outside the time limit and 1,088 abandoned.',
    ],
    discussion: [
      'The likely mechanism is format: a stage race lets a dropped rider finish inside the time cut and start again; a one-day race ends the ride.',
      'A non-finish is not an injury or a crash: neither cause is coded, and riders stop for tactical, mechanical or time-cut reasons.',
      'Class mix differs: one-day lists include national championships and under-23 races with high shares, so the panels are not matched groups.',
    ],
    conclusion:
      'A one-day road race loses about a third of its starters and a stage about one in twenty; the results measure the difference, not its cause.',
  },

  '/charts/grand-tour-stage-length/': {
    background:
      'A grand-tour stage has a published distance. The cyclingdata package collects the stage list of 11 professional races from 1903 to 2024, with distance, stage type and, where recorded, vertical metres.',
    priorArt:
      'Winning speed by decade is charted from Wikipedia infoboxes (CH-016) and gradient from GPX traces for 2017–2023 (CH-017). The stage list itself, 1903–2024 from one source, had not been charted.',
    gap:
      'Before 2017 no open GPX census covers grand-tour routes, and the stage distance series over a century had no chart.',
    problem:
      'Stages today are not held under the same rules as in 1903. Distance is the one field present for every stage in the package.',
    aim:
      'Measure how the median grand-tour road-stage distance changed by decade from 1903 to 2024.',
    objectives: [
      'Keep the three grand tours and road-race stages with a positive distance.',
      'Compute the median and the 10th–90th percentile band for each decade.',
      'Show where the largest change happened and state what distance alone cannot say.',
    ],
    hypothesis:
      'If stages shortened as the sport modernised, the early-century median should sit clearly above the 21st-century median, with the break visible by decade.',
    axes:
      'Vertical: published stage distance (km). Horizontal: decade, 1900s to 2020s. Line: median; band: 10th–90th percentile.',
    derivation:
      'From DT-108 (cyclingdata 0.2.0; MIT published stage facts; owner decision 2026-12-18). Keep the Tour, Giro and Vuelta, road-race stages with distance > 0: 5,417 of 6,118 stages. DT-111 (`scripts/grand_tour_stages.py`); linear-interpolation quantiles.',
    limits:
      'Published stage facts, not measured GPS. Three grand tours only; the 2020s cover 2020–2024; vertical metres are mostly missing; the reasons for the change are not tested.',
    results: [
      '5,417 road stages in 13 decades: the median fell from 311.0 km in the 1900s and 334.0 km in the 1910s to 178.0 km in the 2020s.',
      'The largest break came in the 1930s: the median went from 300.0 km in the 1920s to 199.0 km in the 1930s, a fall of 33.7%.',
      'The band narrowed: p10–p90 was 252.0–423.5 km in the 1900s and 141.1–203.7 km in the 2020s.',
      'The median has stayed between 178.0 and 196.0 km since the 1970s.',
    ],
    discussion: [
      'The break predates television and modern team tactics; the table gives the timing, not the cause.',
      'A shorter distance is not an easier race: climbing and speed are separate, and vertical metres are mostly missing here.',
      'The 2020s hold five seasons, and early decades lean toward the Tour de France.',
    ],
    conclusion:
      'The grand-tour road stage is now a little over half its century-ago length, with most of the fall in the 1930s and a stable median since the 1970s.',
  },

  '/charts/respiratory-rate/': {
    background:
      `Breathing rate is one of the body’s immediate responses to riding. Sport DB 2.0 publishes cardiorespiratory signals recorded with a BioHarness 3.0 chest strap across ${h4F.coverage_sessions.formatted} cycling sessions, each with timed resting, exercise and recovery phases.`,
    priorArt:
      'The project charts power–duration from GoldenCheetah OpenData (CH-032). No chart had used the held Sport DB 2.0 breathing-rate series before H4.',
    gap:
      'Before H4, Sport DB 2.0 was held under CC BY 4.0 but not ingested, so the respiratory-rate study had no chart.',
    problem:
      'A ride has three phases with different breathing demands, and one summary over the whole session would hide how rate changes from rest through exercise to recovery.',
    aim:
      `Describe median breathing rate in the resting, exercise and recovery phases of the deposit’s ${h4F.coverage_sessions.formatted} cycling sessions and how the participants differ.`,
    objectives: [
      `Read the BR series at 1 Hz and the phase bounds from TrNote.txt for all ${h4F.coverage_sessions.formatted} CYC sessions.`,
      `Trim ${h4F.coverage_trim_seconds.formatted} seconds from both ends of each phase and drop values outside 3–80 breaths/min as sensor artefacts.`,
      `Summarise each participant by phase median and compare phase medians across the ${h4F.coverage_sessions.formatted} sessions without fitting a model.`,
    ],
    hypothesis:
      'If breathing tracks exercise demand, every participant’s median should rise from rest to exercise and fall during recovery; the descriptive chart checks that expectation without a formal model.',
    axes:
      'Vertical: breathing rate (breaths/min). Horizontal: session phase — resting, exercise, recovery. Lines: one per participant; bold line: median across participants; bar: interquartile range.',
    derivation:
      `From DS-029 (Sport DB 2.0, CYC folder); scripts/sportdb_respiratory.py writes DT-112 (${h4F.table_rows.formatted} rows): phase medians, age and binary sex code from Dem.txt, rise, exercise/rest ratio, analysed minutes and valid sample counts; ${h4F.coverage_analysed_samples.formatted} of ${h4F.coverage_raw_samples.formatted} 1 Hz samples analysed after boundary and artefact exclusions.`,
    limits:
      `${h4F.coverage_sessions.formatted} sessions from ${h4F.coverage_sessions.formatted} healthy adults aged ${h4F.coverage_age_min.formatted}–${h4F.coverage_age_max.formatted} (${h4F.coverage_sex_code_0.formatted} coded sex 0, ${h4F.coverage_sex_code_1.formatted} coded sex 1), one ride each; no subgroup is compared; uneven phase lengths; chest-strap BR estimate; power, speed, distance and weather absent; S5 stayed above its exercise median in recovery.`,
    results: [
      `All ${h4F.coverage_exercise_above_rest.formatted} participants rose from rest to exercise: median ${h4F.rest_bpm_median.formatted} to ${h4F.exercise_bpm_median.formatted} breaths/min, median rise ${h4F.rise_bpm_median.formatted}.`,
      `Recovery median was ${h4F.recovery_bpm_median.formatted} breaths/min; ${h4F.coverage_recovery_above_rest.formatted} of ${h4F.coverage_sessions.formatted} were above their own resting median and ${h4BelowExercise} of ${h4F.coverage_sessions.formatted} fell below exercise.`,
      `${h4F.coverage_recovery_above_exercise.formatted} session, S5, stayed above exercise in recovery; S7 returned to rest after the longest recovery window.`,
      `The sample is ${h4F.coverage_analysed_samples.formatted} analysed 1 Hz samples from ${h4F.coverage_raw_samples.formatted} raw samples; ${h4F.coverage_out_of_range_total.formatted} values above 80 breaths/min were dropped, ${h4F.coverage_out_of_range_in_window.formatted} inside the analysis windows.`,
    ],
    discussion: [
      'The rise is expected physiology, but its size varies more than twofold across participants; the chart cannot separate fitness from measurement noise or effort.',
      `Recovery was not uniform: ${h4F.coverage_recovery_above_rest.formatted} of ${h4F.coverage_sessions.formatted} stayed above rest and ${h4F.coverage_recovery_above_exercise.formatted} did not fall below exercise, so a stopwatch recovery window is not a fixed measurement.`,
      'With one self-selected session per participant and no power or speed, the chart describes this group and does not test a training effect.',
    ],
    conclusion:
      `Breathing rate rose in every one of the ${h4F.coverage_sessions.formatted} cycling sessions and usually remained above resting level in the first minutes of recovery; the data are a small descriptive sample, not a test of fitness.`,
  },

  '/charts/durability/': {
    background:
      'A long ride asks a rider to keep producing power after a large amount of work has already been done. GoldenCheetah OpenData holds per-sample power in its timeseries table; the streamed summary DT-119 compares early and late power in rides that reach 3,000 kJ.',
    priorArt:
      'The project charts power–duration from one activity shard (CH-032) and breathing rate from Sport DB 2.0 (CH-088). Neither chart measured within-ride durability, and the H2 row carried a written disposition while the timeseries table was unheld.',
    gap:
      'Before PR-002, H2 had no preregistered test or chart; the raw 46.95 GB timeseries table is still not held (LIM-016), but DT-119 preserves an early/late power contrast for every recorded-powered ride of at least 3,000 kJ.',
    problem:
      'How much lower is time-weighted mean power after 3,000 kJ than in the opening 1,000 kJ of the same ride, and does total work predict a deeper fall?',
    aim:
      `Estimate the median within-ride change in time-weighted mean power with a 95% athlete-cluster bootstrap interval across the ${durabilityF.coverage_eligible_rides.formatted} complete rides in DT-120, and report the preregistered secondary work association.`,
    objectives: [
      'Register the hypothesis, metric, inclusion thresholds, uncertainty method and falsifier as PR-002 before reading any outcome aggregate.',
      'Filter DT-119 to rides with at least 600 s in both the early (<1,000 kJ) and late (>=3,000 kJ) buckets, power coverage of at least 95% and finite power values; write every eligible ride to DT-120 without outcome trimming.',
      'Estimate the median change with a 10,000-resample athlete-cluster bootstrap and report the secondary Spearman association with work and work-tertile medians.',
    ],
    hypothesis:
      'H2: time-weighted mean power is lower after 3,000 kJ than in the first 1,000 kJ, so median power_change_pct is below 0 and the 95% interval upper bound is below 0; a material fall is a median at or below -10%. The secondary expectation of a negative rank association with total work was registered and failed.',
    axes:
      'Top panel: vertical rides (count); horizontal within-ride change in time-weighted power, late against early (%), in 10-point bins with an open bin above +100%. Bottom panel: vertical median change (%); horizontal sample tertile of total work (kJ). Lines mark the median, its 95% athlete-cluster bootstrap interval and zero.',
    derivation:
      `From SRC-027/DS-027 the streamed summary DT-119 holds ${durabilityF.coverage_source_rows.formatted} rides >= 3,000 kJ; scripts/goldencheetah_durability.py filters to ${durabilityF.coverage_eligible_rides.formatted} complete rides from ${durabilityF.coverage_athletes.formatted} athletes in DT-120 and computes the preregistered median, athlete-cluster bootstrap interval (${durabilityF.coverage_bootstrap_resamples.formatted} resamples, seed ${durabilityF.coverage_bootstrap_seed.formatted}), work-tertile medians and Spearman association. PR-002 was first committed at 73688ad before any outcome aggregate was computed.`,
    limits:
      'Observational self-selected GoldenCheetah rides; no sport, terrain, temperature, body mass, threshold or W′; unequal early and late window lengths; the 1,000–3,000 kJ gap is excluded; power meters are not laboratory-calibrated; repeated rides are clustered by athlete but confounding and selection remain. Raw timeseries shards are not held under the accepted LIM-016 limit.',
    results: [
      `Median power_change_pct is ${durabilityF.headline.formatted}% (95% athlete-cluster bootstrap CI ${durabilityF.coverage_ci_low_power_change_pct.formatted}% to ${durabilityF.coverage_ci_high_power_change_pct.formatted}%) across ${durabilityF.coverage_eligible_rides.formatted} rides from ${durabilityF.coverage_athletes.formatted} athletes.`,
      `${durabilityF.coverage_share_declining_pct.formatted}% of rides had lower late power and ${durabilityF.coverage_share_material_fade_pct.formatted}% fell by at least ${Math.abs(Number(durabilityF.coverage_material_fade_threshold_pct.value))}%; median early power was ${durabilityF.early_power_w_median.formatted} W against ${durabilityF.late_power_w_median.formatted} W late.`,
      `The secondary Spearman correlation between total work and change is ${durabilityF.coverage_spearman_rho.formatted} (95% CI ${durabilityF.coverage_spearman_ci_low.formatted} to ${durabilityF.coverage_spearman_ci_high.formatted}), and tertile medians are ${durabilityF.coverage_work_tertile_1_median_change_pct.formatted}%, ${durabilityF.coverage_work_tertile_2_median_change_pct.formatted}% and ${durabilityF.coverage_work_tertile_3_median_change_pct.formatted}%: the registered expectation of greater depletion at higher work failed.`,
    ],
    discussion: [
      'The main estimate is a within-ride paired contrast, so stable rider traits cancel; it still describes who rides long and how they pace, not a controlled depletion experiment.',
      'The failed secondary association is informative: rides just above the work floor may include harder efforts with steep late drops, while much longer rides may be steadier, but DT-120 has no sport or intensity label to test that explanation.',
      'The athlete-cluster bootstrap accounts for repeated rides by the same athlete; it does not make the self-selected GoldenCheetah sample representative of cyclists.',
    ],
    conclusion:
      `Across ${durabilityF.coverage_eligible_rides.formatted} long rides, time-weighted power in the late bucket was a median ${Math.abs(Number(durabilityF.headline.value)).toFixed(1)}% below the early bucket, with the preregistered material-fade threshold cleared; total work did not predict a steeper fall, so the secondary hypothesis failed.`,
  },

  '/charts/tt-pacing/': {
    background:
      'A short time trial rewards pacing: start too hard and the closing half falls away; start too easily and time is lost. GoldenCheetah OpenData holds a free-text activities.sport field that often carries the activity title, and its timeseries table holds the per-second power needed to compare the two halves of a ride.',
    priorArt:
      'The project charts power–duration (CH-032), long-ride durability (CH-089) and breathing rate (CH-088). None of them measured the opening half of a 20 km time trial against a recorded threshold; H3 had carried a written disposition because the source has no controlled time-trial field.',
    gap:
      'Before PR-003, H3 had no preregistered proxy rule or chart. The held activities table is one row per activity and its sport field is free text; many titles name a time trial (TT, ITT, CLM, Zeitfahren), but the label also covers easier rides on a time-trial bike, and the raw timeseries shards remain unheld under LIM-016.',
    problem:
      'In rides whose free-text title marks a time trial of about 20 km, does the opening half average above the athlete’s recorded threshold power, and how does the second half compare?',
    aim:
      `Register an explicit title-and-distance proxy rule as PR-003, then estimate median first-half power as a percentage of recorded cp_setting with a 95% athlete-cluster bootstrap interval across the title-labelled 18–22 km rides, and describe the first-minus-second-half contrast with a Bland–Altman summary.`,
    objectives: [
      'Register the title terms, session-modifier exclusions, 18.0–22.0 km band, cp_setting requirement, quality thresholds, uncertainty method and falsifier as PR-003 before reading any per-second outcome.',
      'Stream only the timeseries shards holding the selected athletes, verify each by size and SHA-256 against DT-095, extract candidate samples and delete each raw shard; write every eligible ride to DT-121 without outcome trimming.',
      'Estimate the median first-half power as a percentage of recorded CP, the share above CP and the first-minus-second-half contrast with a 10,000-resample athlete-cluster bootstrap; report the Bland–Altman summary.',
    ],
    hypothesis:
      'H3: riders start a 20 km time trial above threshold, so median first-half power is above 100% of recorded cp_setting and the 95% interval lower bound clears 100%; a material start is at least 105%. The secondary expectation is a positive first-minus-second-half difference (a positive split).',
    axes:
      'Top panel: vertical first-half power as a percentage of recorded cp_setting; horizontal ride distance (km); one dot per ride, filled orange when the first half exceeds recorded CP, with the 100% and 105% lines, the median and its 95% athlete-cluster bootstrap band. Bottom panel: Bland–Altman of first-half minus second-half power (W) against the mean of the two halves (W), with zero, the mean difference and the 95% limits of agreement.',
    derivation:
      `scripts/goldencheetah_tt_pacing.py reads the held activities table (9 shards, 2,612,687 activities) and applies PR-003: ${ttF.coverage_tt_label_in_band.formatted} title-and-distance matches, ${ttF.coverage_excluded_modifier.formatted} recovery-titled ride and ${ttF.coverage_excluded_no_cp_setting.formatted} ride without cp_setting removed, leaving ${ttF.coverage_candidate_rides_expected.formatted} candidates from ${ttF.coverage_candidate_athletes_expected.formatted} athletes. Only the ${ttF.coverage_timeseries_shards_processed.formatted} timeseries shards holding those athletes were streamed and deleted; ${ttF.coverage_excluded_coverage_lt_95.formatted} candidate failed the 95% power-coverage floor, leaving ${ttF.coverage_eligible_rides.formatted} rides from ${ttF.coverage_athletes.formatted} athletes in DT-121. PR-003 was first committed at 3bdda55 before any outcome was read.`,
    limits:
      'Small self-selected sample; the time-trial label is free text and mixes race efforts with easier rides on a time-trial bike; cp_setting is the athlete’s recorded threshold setting, not a laboratory test; road and virtual rides are mixed; terrain, weather, body mass and W′ are not held; repeated rides by one athlete are clustered in the bootstrap; only 8 of the 92 timeseries shards were needed and the raw table is not held under the accepted LIM-016 limit.',
    results: [
      `Median first-half power is ${ttF.headline.formatted}% of recorded CP (95% athlete-cluster bootstrap CI ${ttF.coverage_ci_low_first_half_cp_pct.formatted}% to ${ttF.coverage_ci_high_first_half_cp_pct.formatted}%) across ${ttF.coverage_eligible_rides.formatted} rides from ${ttF.coverage_athletes.formatted} athletes; ${ttF.coverage_share_above_cp_pct.formatted}% of rides start above CP (95% CI ${ttF.coverage_share_above_cp_ci_low_pct.formatted}% to ${ttF.coverage_share_above_cp_ci_high_pct.formatted}%).`,
      `The median first-minus-second-half difference is ${ttF.coverage_median_half_diff_w.formatted} W (95% CI ${ttF.coverage_ci_low_half_diff_w.formatted} to ${ttF.coverage_ci_high_half_diff_w.formatted} W); the Bland–Altman mean difference is ${ttF.coverage_bland_altman_mean_diff_w.formatted} W (SD ${ttF.coverage_bland_altman_sd_w.formatted} W; 95% limits ${ttF.coverage_bland_altman_loa_low_w.formatted} to ${ttF.coverage_bland_altman_loa_high_w.formatted} W).`,
      `Median half power is ${ttF.coverage_median_first_half_power_w.formatted} W first against ${ttF.coverage_median_second_half_power_w.formatted} W second, with a median recorded threshold of ${ttF.coverage_median_cp_setting_w.formatted} W and median ride ${ttF.coverage_median_distance_km.formatted} km in ${(Number(ttF.coverage_median_duration_s.value) / 60).toFixed(1)} min.`,
    ],
    discussion: [
      'The registered above-threshold claim failed: the median sits well below 100% of recorded CP and the interval reaches both sides of it, so the chart is published with the failure in its title and no population claim.',
      'The title proxy is the main weakness. A title of “TT” does not distinguish a race effort from an easier ride on a time-trial bike, and several rides here average roughly half their recorded threshold; that is a limitation of this registered rule, not a licence to add a post-hoc effort filter.',
      'The sample is below the registered 30-ride floor and every cluster resample moves only seven athletes, so intervals are wide; a cleaner effort label would need a new preregistered study and a controlled time-trial field or explicit rules.',
    ],
    conclusion:
      `In the ${ttF.coverage_eligible_rides.formatted} title-labelled 18–22 km time-trial rides, the opening half averaged ${ttF.headline.formatted}% of recorded CP and only ${ttF.coverage_share_above_cp_pct.formatted}% started above threshold, so the preregistered above-threshold expectation failed; the result is descriptive and the title proxy mixes race efforts with easier rides.`,
  },
};

export interface BranchNote {
  background: string;
  priorArt: string;
  gap: string;
}

export const branchNotes: Record<string, BranchNote> = {
  machine: {
    background: 'The machine is the part of cycling that can be measured directly: mass, geometry, tyre width and price. This branch asks what is ridden and whether it fits.',
    priorArt: 'Bike geometries are published by makers, and Bike Book holds a large CC BY-SA set of models. Price and mass are published per model, not in one open table.',
    gap: 'No geometry dataset is held. Stack and reach, price and mass cannot be plotted until one source is acquired under a stated cap.',
  },
  kit: {
    background: 'Kit is the visible edge of a team: colour, maker and sponsor names. It is also a contract market with dates, which makes it countable.',
    priorArt: 'The Kit Index records brands, colours, suppliers and deals. Wikidata records team sponsors. Wikimedia Commons holds free-licensed jersey graphics.',
    gap: 'Kit data is fragmented: colour, maker, sponsor and contract live in different tables with different coverage.',
  },
  rider: {
    background: 'A rider is a body and a career. The career can be counted from results; the body needs physiology data, of which only fragments are held.',
    priorArt: 'The UCI results deposit gives 51,861 riders and 3.3 million results for 2010–2020. GoldenCheetah OpenData offers power and timeseries-derived summaries under CC0, and Sport DB 2.0 offers 12 cycling breathing-rate sessions under CC BY 4.0.',
    gap: 'The held GoldenCheetah tables give descriptive power profiles (H1) and a long-ride durability contrast (H2), and Sport DB 2.0 gives breathing rate (H4). Time-trial pacing (H3) is charted from free-text activity titles under PR-003, but that proxy is small and the above-threshold claim failed; laboratory physiology, body mass and W′ are not held.',
  },
  'racing-events': {
    background: 'Racing produces a result for every edition: a winner, a time and a route. That makes it the densest part of the handbook.',
    priorArt: 'The pro race corpus holds 8,094 editions, the UCI deposit 9,749 race-years, and 8,092 GPX routes carry their own geometry.',
    gap: 'Pre-2010 results are held at top-ten depth only, and stage-level results are not open across all eras.',
  },
  'places-routes-touring': {
    background: 'Cycling happens somewhere. Route geometry, terrain and long-distance networks describe the ground under the ride.',
    priorArt: 'OpenStreetMap holds EuroVelo relations under ODbL. The route census holds 8,092 race GPX traces. Free elevation tiles cover Europe.',
    gap: 'Development status for EuroVelo is not open, and the destination brochures from the earlier build were lost. Month suitability has no rows.',
  },
  'safety-law-harm': {
    background: 'Harm is the part of cycling that policy cares about most, and the part with the weakest open denominators.',
    priorArt: 'National casualty files such as STATS19 (OGL) and FARS are registered as targets. None is held.',
    gap: 'No casualty dataset is held, and casualties per billion km needs both a count and distance travelled. Neither is present.',
  },
  'culture-history': {
    background: 'Cycling has a written record: articles, books, films and language. Its size and shape can be counted even when its meaning cannot.',
    priorArt: 'The Wikipedia cycling corpus census measures 7,304 articles and 76.7 MB of text. Pageviews and Ngrams are identified, not fetched.',
    gap: 'The only culture data held is a census of Wikipedia. It measures how much is written, not what happened or who read it.',
  },
  'economy-industry': {
    background: 'Money in cycling is mostly private: team budgets, supplier contracts and race fees. Only fragments are public.',
    priorArt: 'Company filings are public in some countries. Two are held and read by rubric: Ineos Grenadiers FY2025, with 47.47 million pounds of turnover and 35 staff, and Captains of Cycling 2022–2025, with 7.82 million euro of staff costs on 40.4 FTE in the last year.',
    gap: 'Two team-years are not a market. Prize schedules and trade data are held; a cross-team budget comparison still needs a legal-entity map for every season, so only one company is charted.',
  },
};

export function resolveStudy(path: string, branchSlug: string): ChartStudy {
  const note = branchNotes[branchSlug] ?? branchNotes.kit;
  const specific = chartStudies[path];
  return {
    background: specific?.background ?? note.background,
    priorArt: specific?.priorArt ?? note.priorArt,
    gap: specific?.gap ?? note.gap,
    problem:
      specific?.problem ??
      `This page sets out what the ${branchSlug.replace(/-/g, ' ')} branch holds, what it does not hold, and what the record can support.`,
    aim:
      specific?.aim ??
      'State the held data, the method and the limits in one place, so a reader can check the page rather than trust it.',
    objectives: specific?.objectives ?? [
      'Name the source, licence and sample for the page.',
      'Separate what is held from what is missing.',
      'Give the next honest step, not a placeholder figure.',
    ],
    hypothesis:
      specific?.hypothesis ??
      'If the held record is enough, the page can answer its question without an estimate. If it is not, the gap is named.',
    axes: specific?.axes ?? 'Not applicable: this page is not a plotted series.',
    derivation:
      specific?.derivation ??
      'Each figure on the page comes from a registered table or source, with its own method row in the data register.',
    limits: specific?.limits ?? 'The limits are listed on the page. A missing row is treated as missing, never as zero.',
    results: specific?.results ?? [
      'The page records what is held, what is missing and why.',
      'No figure is estimated to fill a gap.',
    ],
    discussion: specific?.discussion ?? [
      'A named gap is a result. It says what the next acquisition must contain.',
      'The record is a snapshot with a date, not a live feed.',
    ],
    conclusion:
      specific?.conclusion ??
      'The page states the evidence and the limits together, so the reader can judge what the record supports.',
  };
}

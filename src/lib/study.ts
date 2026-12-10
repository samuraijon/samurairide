/**
 * The study behind each page.
 *
 * Every page carries the same structure: introduction (background, prior art,
 * gap, problem, aims, objectives, hypothesis), methods, results, discussion,
 * conclusion and a question bank. Chart entries state the axes in words, because
 * a reader should not have to guess what the vertical axis measures.
 */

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
  questions: string[];
}

export const methodQuestions = [
  'What is the sample size, and where does the sample come from?',
  'Which years and which countries does the record cover?',
  'Which rows are missing, and how would they move the answer?',
  'Is the vertical axis a count, a share, a rate or a time?',
  'Is the horizontal axis a year, a distance, a category or a rank?',
  'Are the panels on the same scale, or does each panel have its own?',
  'What uncertainty is shown, and what uncertainty is hidden?',
  'What would falsify the finding on this page?',
  'Which single choice in the method could move the number most?',
  'Is the pattern a change in the sport, or a change in the record?',
  'Can this figure be rebuilt from the published table and script?',
  'Which number here is a lower bound, an upper bound or an estimate?',
];

export const chartStudies: Record<string, ChartStudy> = {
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
    questions: [
      'What was the winning speed of the first Tour in 1903?',
      'Which edition has the highest winning speed?',
      'Which edition has the lowest winning speed?',
      'How much shorter is a modern Tour than a 1920s Tour?',
      'Did speed rise in every decade?',
      'What does the 1990–2026 fit say per year?',
      'How wide is the spread around the trend line?',
      'Is the fastest edition also the shortest?',
    ],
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
    questions: [
      'Who is the youngest Tour winner?',
      'Who is the oldest Tour winner?',
      'What is the mean winner age?',
      'What is the median winner age?',
      'Has the median moved since 1903?',
      'Did the spread of ages change?',
      'Are recent winners younger than the century average?',
      'Does a flat winner age mean riders peak at 28?',
    ],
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
    questions: [
      'How many riders have won the Tour more than once?',
      'Who has the longest span between first and last title?',
      'What share of editions do repeat winners hold?',
      'Did any rider win in non-consecutive years?',
      'How many riders won exactly once?',
      'Is a long span proof of dominance?',
      'Which decade has the most repeat winners?',
      'Does the chart include second places?',
    ],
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
    questions: [
      'What is the median kit deal length?',
      'How many deals are still open?',
      'Why not take a simple average?',
      'What does right-censoring mean here?',
      'How wide is the 95% band?',
      'When does the number at risk become small?',
      'Do longer deals cluster in one era?',
      'Does the chart cover every professional team?',
    ],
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
    questions: [
      'Which colour family is most common?',
      'What is the largest share any family has held?',
      'How many teams does the record cover?',
      'Does the women’s record start in 2010?',
      'How many teams change colour family?',
      'Which team changes most often?',
      'Are the family panels on the same scale?',
      'Does a colour change follow a new sponsor?',
    ],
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
    questions: [
      'What speed did the 2010 study call the plateau?',
      'Which years define the post-1993 period?',
      'What is the median Tour speed since 2008?',
      'How many editions since 2008 are above the plateau?',
      'Does the chart refit the published model?',
      'Are the era means from this data or from the paper?',
      'Did the pre-1993 editions sit below the plateau?',
      'What could cause the shift?',
    ],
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
    questions: [
      'What share of races are won by a local rider?',
      'Which class has the highest home-win rate?',
      'Which class has the lowest?',
      'Are national championships included?',
      'What interval is drawn?',
      'How does the model perform on unseen years?',
      'Does the chart use region or country?',
      'Could a strong national calendar explain the pattern?',
    ],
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
    questions: [
      'What is the median observed career?',
      'How many riders are in the table?',
      'How many are still active at 2020?',
      'What does right-censoring change?',
      'Why is left truncation a limit?',
      'How are riders identified?',
      'Does the curve cover riders before 2010?',
      'Is two seasons a physiological limit?',
    ],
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
    questions: [
      'How many routes are sampled?',
      'What is the median climbing per 100 km?',
      'How hilly is the flattest tenth?',
      'What share climbs more than 1,500 m per 100 km?',
      'How is the profile resampled?',
      'Are the bands 10–90th percentile?',
      'Does the sample agree with the census?',
      'Why can two routes with the same total look different?',
    ],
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
    questions: [
      'What is the median steepest kilometre?',
      'What is the 90th percentile?',
      'What is the steepest kilometre in the sample?',
      'Why ignore descents?',
      'How wide is the window?',
      'How is elevation smoothed?',
      'Is the distribution skewed?',
      'Would a shorter window give a higher maximum?',
    ],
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
    questions: [
      'Does a longer race mean a slower winner?',
      'How much speed does 10 m/km of climbing cost?',
      'What are the climbing tercile cuts?',
      'How many editions are in the fit?',
      'Which editions are excluded?',
      'What is the R²?',
      'Is distance or climbing the better predictor?',
      'Could weather explain the residual?',
    ],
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
    questions: [
      'Which grand tour is fastest since 2000?',
      'Which was fastest in 1950–1979?',
      'How many editions are drawn?',
      'Why is the 1912 Giro excluded?',
      'How is the median line built?',
      'Is the gap proof that the Tour is harder?',
      'Are the race distances comparable?',
      'What does one km/h across three weeks mean?',
    ],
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
    questions: [
      'What does one m/km of climbing cost in speed?',
      'Is the relationship linear?',
      'How many editions are joined?',
      'How is gradient measured?',
      'What does the density grid add?',
      'Were any editions imputed?',
      'Is the slope a physical law?',
      'Which part of the gradient range is thin?',
    ],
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
    questions: [
      'How many races are drawn?',
      'What is the speed gap between the flattest and steepest race?',
      'How many editions must a race have?',
      'What does dot area mean?',
      'Are race names merged?',
      'Is the relationship controlled for field strength?',
      'Why use medians rather than means?',
      'Is the spread larger than the era effect?',
    ],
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
    questions: [
      'Which decade is fastest for each race?',
      'What is the Tour’s 2020s median?',
      'Do the panels share a y-axis?',
      'What do the boxes and whiskers mean?',
      'How many editions are in the 2020s?',
      'Why are early boxes wider?',
      'Is the 2020s median reliable?',
      'Does the chart include the 1912 Giro?',
    ],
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
    questions: [
      'How many sponsors does a team carry in 2026?',
      'Did the mean rise or fall?',
      'Did the median move?',
      'How many statements are open-ended?',
      'How many statements lack a start date?',
      'Is the rise a real change or a record effect?',
      'How many teams are held per season?',
      'Does a parent group and its brand count twice?',
    ],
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
    questions: [
      'How many statements are open?',
      'Are departures undercounted?',
      'What counts as an arrival?',
      'Do bars count teams or statements?',
      'Why are some seasons absent?',
      'Is a parent group one statement or two?',
      'Which season has the most arrivals?',
      'Can churn be estimated from this table?',
    ],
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
    questions: [
      'Which country has the most kit brands?',
      'What share do the top three hold?',
      'How many brands have no country?',
      'Is country the same as manufacturing country?',
      'How many countries are in the table?',
      'Why are only 15 plotted?',
      'Does the count include in-house team kit?',
      'Which country is the largest in Europe?',
    ],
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
    questions: [
      'How many brands have a founding year?',
      'Which brand is oldest?',
      'What share of brands is undated?',
      'Why not estimate the missing years?',
      'Which decade has the most foundings?',
      'Is the dated set representative?',
      'Does age mean the brand still exists?',
      'Could a brand be older than its recorded year?',
    ],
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
    questions: [
      'How many groups own brands in the index?',
      'Which group holds the most brands?',
      'How many brands have no recorded owner?',
      'Is a missing owner the same as independence?',
      'Are owner groups counted across countries?',
      'Does the chart show market share?',
      'How many brands are in the largest group?',
      'Could a group own brands outside the index?',
    ],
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
    questions: [
      'How many team-seasons are in the atlas?',
      'How many teams?',
      'How many rows carry a maker?',
      'How many rows are dated?',
      'How many rows are women’s teams?',
      'Is the colour measured or stated?',
      'Can the two colour sources be averaged?',
      'Which teams are missing, and why?',
    ],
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
    questions: [
      'How many events were checked?',
      'How many have a citable field size?',
      'What is the smallest field?',
      'What is the largest field?',
      'Which figures are official?',
      'Why are four events absent?',
      'Are finishers the same as starters?',
      'Can the bars be read as one series?',
    ],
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
    questions: [
      'How many articles are in the corpus?',
      'How much text does it hold?',
      'What share is in the top 10% of pages?',
      'Why can category totals not be summed?',
      'How deep was the crawl?',
      'Is this all cycling writing?',
      'Do the category counts match the live site?',
      'Does a long article mean a good one?',
    ],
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
    questions: [
      'How many EuroVelo routes are drawn?',
      'What is the total mapped length?',
      'Which route is longest?',
      'Is this the official EuroVelo line?',
      'Why is development status missing?',
      'What licence covers the geometry?',
      'How many drawing levels are there?',
      'Why does the map load detail only on zoom?',
    ],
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
    questions: [
      'How much do the routes climb in total?',
      'Which route is hilliest per km?',
      'Which route is flattest?',
      'What is the highest sampled point?',
      'Why is this a lower bound?',
      'How often is the route sampled?',
      'What is the 10 m hysteresis?',
      'Is the highest pixel a summit?',
    ],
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
    questions: [
      'How many pedal-cycle casualties were recorded in 2023?',
      'Which age band has the most casualties?',
      'How many were killed?',
      'What share of all casualties were killed or seriously injured?',
      'Which band has the highest killed-or-seriously-injured share?',
      'How does that share change from 0–15 to 75+?',
      'How many casualties were aged 25–34?',
      'How many were 75 or over?',
      'How many records were dropped for an unknown age?',
      'What share of casualties aged 55 and over were killed or seriously injured?',
      'Does the table measure risk per kilometre?',
      'Which country does the table cover?',
      'Why can the 25–34 peak not be called the most dangerous age?',
      'Are slight injuries fully counted?',
    ],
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
    questions: [
      'How many casualties were on 30 mph roads?',
      'How many were on 20 mph roads?',
      'What share of casualties were killed or seriously injured at 20 mph?',
      'What share at 60 mph?',
      'Which limit has the most casualties?',
      'Which limit has the highest severity share?',
      'How many casualties were on 70 mph roads?',
      'Why is the 70 mph share lower than 60?',
      'Is the posted limit a measured speed?',
      'Does the chart measure risk per mile?',
      'Why do 20 mph roads hold so many casualties?',
      'How many casualties were killed or seriously injured in total?',
      'Were any casualties dropped for an unknown limit?',
      'Which country does the table cover?',
    ],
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
    questions: [
      'How many edition pairs are compared?',
      'What share of a one-day route comes back at the median?',
      'What share of a stage route comes back at the median?',
      'How many one-day pairs keep at least 80% of the route?',
      'How many stage pairs keep under 20%?',
      'Which races return the same course every year?',
      'Which races change the most?',
      'What grid size is used?',
      'Does a reversed course count as shared?',
      'Why can a change of GPX provider look like a route change?',
      'Which years does the deposit cover?',
      'Are short and long routes weighted equally?',
      'Why is a renamed stage absent rather than zero?',
      'What would a race-page map of all editions add?',
    ],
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
    questions: [
      'How many pedal-cycle casualties were recorded in 2023?',
      'What share involved a car or taxi?',
      'How many casualties involved a van or lorry?',
      'How many had no motor vehicle involved?',
      'Which group has the highest killed-or-seriously-injured share?',
      'What is that share?',
      'What is the share for the car group?',
      'Which group is least severe?',
      'How many casualties were killed or seriously injured in total?',
      'Does this chart show who caused the crash?',
      'Why can a solo fall appear as no motor vehicle?',
      'Why might the no-motor-vehicle share be inflated?',
      'How were the vehicle types grouped?',
      'Does the table measure risk per kilometre?',
    ],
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
    questions: [
      'What is the median 5-second power in W/kg?',
      'What is the median 60-minute power?',
      'By what factor do the two differ?',
      'What is the median 20-minute power?',
      'How many riders sit behind the 60-minute point?',
      'How many riders sit behind the 5-second point?',
      'Which end of the curve has the wider percentile band?',
      'Why does the 60-minute point have fewer riders?',
      'Is a best effort the same as a laboratory test?',
      'Does the table include running activities?',
      'What share of the full OpenData deposit is held?',
      'Why can the page not separate fitness from pacing?',
    ],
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
    questions: [
      'What was EU bicycle-manufacturing turnover in 2023?',
      'How many people did the sector employ?',
      'Which country has the largest turnover?',
      'Which country has the highest turnover per person?',
      'What is Romania’s turnover per person?',
      'How many enterprises are in the EU total?',
      'Do the ten countries sum to the EU total?',
      'Which years does the table cover?',
      'Does NACE 30.92 include only bicycles?',
      'Is employment counted in full-time equivalents?',
      'What market facts are missing?',
      'Why is the EU row not a sum of the bars?',
    ],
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
    questions: [
      'How many views did the Tour page get in 2022?',
      'How many views did it get in 2025?',
      'Which month has the highest count, and for which page?',
      'Which month does the Tour page peak in each year?',
      'Which month does the Giro peak in?',
      'Which month does the Vuelta peak in?',
      'How many months are in the table?',
      'Is 2026 a complete year?',
      'Are the three series on one vertical scale?',
      'Does a pageview count a person or a request?',
      'What does the API exclude?',
      'Why can a fall mean better search answers rather than less interest?',
    ],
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
    questions: [
      'What is the median road list price in 2010?',
      'What is the median road list price in 2026?',
      'By what factor did the road median rise?',
      'What is the median mountain price in 2026?',
      'What is the median gravel price in 2026?',
      'What is the median city price in 2010 and 2026?',
      'How many road models are behind the 2026 point?',
      'How many models are behind the 2010 road point?',
      'Which currency is used, and which currencies were excluded?',
      'Does the chart show list price or price paid?',
      'Why can a rising median be a change in the catalogue?',
      'Why is a mass axis still missing?',
    ],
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
    questions: [
      'How many road size rows does the table hold?',
      'How many gravel and cyclocross size rows does it hold?',
      'What is the median road stack and reach?',
      'What is the median gravel stack and reach?',
      'How many millimetres of stack separate the two medians?',
      'Which 20 mm cell holds the most road sizes?',
      'Which 20 mm cell holds the most gravel sizes?',
      'Do the two panels share one scale?',
      'Which category has more models behind it?',
      'How many sizes were dropped for missing stack or reach?',
      'Does the table include mountain bikes?',
      'Why can this table not say what riders bought?',
    ],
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
      'Road bikes now ship on 28 mm, a tyre that was gravel-width in 2010. Gravel moved further, to 44 mm, so the categories remain distinct in the catalogue.',
    questions: [
      'What was the median road tyre in 2010?',
      'What is the median road tyre in 2026?',
      'What was the median gravel tyre in 2010?',
      'What is the median gravel tyre in 2026?',
      'Which category has the widest median in 2026?',
      'How many road models sit behind the 2026 point?',
      'How many gravel models sit behind the 2010 point?',
      'Which year-category groups are suppressed, and why?',
      'Is the value a fitted tyre or a clearance figure?',
      'Does the table include e-bikes?',
      'What do p25 and p75 add to the median?',
      'Why is a rider survey needed to read preference?',
    ],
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
    questions: [
      'What share of casualties at roundabouts involved a car?',
      'Where is the van or lorry share highest?',
      'Where is the no-motor-vehicle share highest?',
      'How many cells are in the table?',
      'Why is a pedal cycle never the other vehicle?',
      'How are two or more other vehicles counted?',
      'Why is a high car share not a risk finding?',
      'How small is the slip-road cell?',
      'Does each row add to 100%?',
      'Which junction has the lowest car share?',
      'What exposure data would turn this into a risk table?',
      'Are unknown junctions included?',
    ],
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
    questions: [
      'Which year did bike pass bicycle?',
      'Which year did cyclist pass bicyclist?',
      'What was bicycle at its peak?',
      'How large is bike in 2019?',
      'What happened to velocipede?',
      'Which corpus is used?',
      'Is the query case-sensitive?',
      'What does smoothing 0 mean?',
      'Do the two panels share a scale?',
      'Why was the term list fixed before the fetch?',
      'Can a word lose share while appearing more often?',
      'Does the corpus include magazines and websites?',
    ],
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
    questions: [
      'How many pedal-cycle casualties are in the table?',
      'Which junction type holds the most casualties?',
      'What share of casualties is at a T-junction?',
      'Which junction type has the highest serious share?',
      'How many casualties sit behind the slip-road figure?',
      'What is the overall serious share?',
      'Why is junction_detail_historic used instead of junction_detail?',
      'Does the chart rank junctions by risk?',
      'What exposure data would make a risk rate possible?',
      'Why is the non-junction group a limit?',
      'Are slight injuries under-reported?',
      'Does the chart cover walking or driving casualties?',
    ],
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
    questions: [
      'How many editions and races are drawn?',
      'What does the vertical axis measure?',
      'Why compare a race with itself?',
      'What is the median change on the windiest fifth of days?',
      'What is the difference between wet and dry days?',
      'How strong is the wind correlation?',
      'Where is the weather measured?',
      'Is the daily maximum the race-hour wind?',
      'Why are stage races excluded?',
      'Why are eight rows rejected?',
      'How big is an ordinary year-to-year change?',
      'What would a headwind analysis need that this table does not hold?',
    ],
  },
};

export interface BranchNote {
  background: string;
  priorArt: string;
  gap: string;
  questions: string[];
}

export const branchNotes: Record<string, BranchNote> = {
  machine: {
    background: 'The machine is the part of cycling that can be measured directly: mass, geometry, tyre width and price. This branch asks what is ridden and whether it fits.',
    priorArt: 'Bike geometries are published by makers, and Bike Book holds a large CC BY-SA set of models. Price and mass are published per model, not in one open table.',
    gap: 'No geometry dataset is held. Stack and reach, price and mass cannot be plotted until one source is acquired under a stated cap.',
    questions: [
      'What is stack and reach, and why do they matter?',
      'How has frame material changed over time?',
      'Is there a relationship between price and mass?',
      'How wide are tyres on road bikes now?',
      'Do e-bikes weigh much more than acoustic bikes?',
      'Which bike categories have the most models?',
      'Has geometry become more aggressive?',
      'What is the difference between endurance and race fit?',
      'How many gears does a modern road bike have?',
      'Does a lighter bike make a faster rider?',
      'What data would answer the fit question?',
      'Which source could unblock this branch?',
    ],
  },
  kit: {
    background: 'Kit is the visible edge of a team: colour, maker and sponsor names. It is also a contract market with dates, which makes it countable.',
    priorArt: 'The Kit Index records brands, colours, suppliers and deals. Wikidata records team sponsors. Wikimedia Commons holds free-licensed jersey graphics.',
    gap: 'Kit data is fragmented: colour, maker, sponsor and contract live in different tables with different coverage.',
    questions: [
      'Which jersey colour is most common?',
      'How long does a kit deal last?',
      'Which makers supply the most teams?',
      'How often do teams change colour?',
      'Do teams carry more sponsors than before?',
      'Where are kit brands registered?',
      'How many kit brands are dated?',
      'Who owns the kit brands?',
      'How many women’s teams are in the kit record?',
      'Is a jersey colour measured or stated?',
      'What share of teams have a recorded maker?',
      'What would a full kit record need?',
    ],
  },
  rider: {
    background: 'A rider is a body and a career. The career can be counted from results; the body needs physiology data that is not held.',
    priorArt: 'The UCI results deposit gives 51,861 riders and 3.3 million results for 2010–2020. GoldenCheetah OpenData offers power files under CC0.',
    gap: 'No physiology dataset is held, so power–duration, durability and pacing cannot be drawn. The branch holds a career table only.',
    questions: [
      'How long does a professional career last?',
      'How many riders are still active?',
      'What is a power–duration curve?',
      'Do riders peak at a fixed age?',
      'How many seasons does a neo-pro get?',
      'What is durability in cycling?',
      'Can career length be predicted from results?',
      'How many women are in the results table?',
      'What does left truncation mean here?',
      'Which physiology source is missing?',
      'What is CP and W prime?',
      'What would falsify a peak-age claim?',
    ],
  },
  'racing-events': {
    background: 'Racing produces a result for every edition: a winner, a time and a route. That makes it the densest part of the handbook.',
    priorArt: 'The pro race corpus holds 8,094 editions, the UCI deposit 9,749 race-years, and 8,092 GPX routes carry their own geometry.',
    gap: 'Pre-2010 results are held at top-ten depth only, and stage-level results are not open across all eras.',
    questions: [
      'Who wins, and how fast?',
      'Does a longer race mean a slower winner?',
      'Do local riders win local races?',
      'How much does a route climb?',
      'What is the steepest kilometre?',
      'Which grand tour is fastest?',
      'Has winning speed plateaued?',
      'How big is a gran fondo field?',
      'How old is a Tour winner?',
      'How long do winners keep winning?',
      'What is missing before 2010?',
      'Can stage results be added without a licence?',
    ],
  },
  'places-routes-touring': {
    background: 'Cycling happens somewhere. Route geometry, terrain and long-distance networks describe the ground under the ride.',
    priorArt: 'OpenStreetMap holds EuroVelo relations under ODbL. The route census holds 8,092 race GPX traces. Free elevation tiles cover Europe.',
    gap: 'Development status for EuroVelo is not open, and the destination brochures from the earlier build were lost. Month suitability has no rows.',
    questions: [
      'Where do the EuroVelo routes run?',
      'How much does each route climb?',
      'How long is the mapped network?',
      'Which route is hilliest?',
      'How much of EuroVelo is built?',
      'What is the highest point on the network?',
      'How hilly is a race route?',
      'What is the steepest kilometre?',
      'Can route geometry be republished?',
      'Which months suit a route?',
      'How detailed is the map?',
      'What does ODbL require?',
    ],
  },
  'safety-law-harm': {
    background: 'Harm is the part of cycling that policy cares about most, and the part with the weakest open denominators.',
    priorArt: 'National casualty files such as STATS19 (OGL) and FARS are registered as targets. None is held.',
    gap: 'No casualty dataset is held, and casualties per billion km needs both a count and distance travelled. Neither is present.',
    questions: [
      'How dangerous is cycling per kilometre?',
      'Who bears the harm?',
      'Are helmet laws effective?',
      'How many cyclists are injured each year?',
      'What is the exposure denominator?',
      'Do race crashes differ from road crashes?',
      'Which country has the safest roads?',
      'How are crash causes coded?',
      'What is a near miss?',
      'Does infrastructure change the rate?',
      'Which dataset would unblock this branch?',
      'Why is a count without exposure misleading?',
    ],
  },
  'culture-history': {
    background: 'Cycling has a written record: articles, books, films and language. Its size and shape can be counted even when its meaning cannot.',
    priorArt: 'The Wikipedia cycling corpus census measures 7,304 articles and 76.7 MB of text. Pageviews and Ngrams are identified, not fetched.',
    gap: 'The only culture data held is a census of Wikipedia. It measures how much is written, not what happened or who read it.',
    questions: [
      'How much is written about cycling?',
      'Is the coverage concentrated?',
      'When did the bicycle become popular?',
      'How did racing spread across countries?',
      'Which terms entered the language first?',
      'How many people read cycling articles?',
      'What is missing from the corpus?',
      'Does article length mean importance?',
      'Which categories overlap?',
      'How did women’s cycling appear in the record?',
      'What would a pageview series add?',
      'Why freeze a term list before a trend?',
    ],
  },
  'economy-industry': {
    background: 'Money in cycling is mostly private: team budgets, supplier contracts and race fees. Only fragments are public.',
    priorArt: 'Company filings are public in some countries. One team-year is held: Ineos Grenadiers FY2025, with 47.47 million pounds of turnover and 35 staff.',
    gap: 'One team-year is not a market. Prize schedules, team budgets and trade data are named or partially held, not joined.',
    questions: [
      'How much does a team spend?',
      'Where does sponsorship money go?',
      'How big is the bicycle market?',
      'What is a grand-tour prize purse?',
      'Do men and women earn the same?',
      'How many staff does a team employ?',
      'Is cycling tourism measurable?',
      'Which teams file public accounts?',
      'How concentrated is the industry?',
      'What is missing from team filings?',
      'Can budgets be compared across countries?',
      'What would a market estimate need?',
    ],
  },
};

export function resolveStudy(path: string, branchSlug: string): ChartStudy {
  const note = branchNotes[branchSlug] ?? branchNotes.kit;
  const specific = chartStudies[path];
  const pageQuestions = [
    'What does this page hold, and what does it not hold?',
    'Which source and licence does each number rest on?',
    'What is the sample size here?',
    'Which rows are missing, and why?',
    'What would make this page wrong?',
    'What should a reader check before reusing a figure?',
    'Which source would fill the largest gap?',
    'Which claim here is a statement of absence?',
  ];
  const questions = [
    ...(specific?.questions ?? []),
    ...note.questions,
    ...(specific ? [] : pageQuestions),
    ...methodQuestions,
  ].filter((q, i, all) => all.indexOf(q) === i);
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
    questions: questions.slice(0, 34),
  };
}

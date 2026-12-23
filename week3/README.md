# Fit For Fast week 3: answers to the five questions

Men's match bowling only. These results show how much bowlers bowled, not injuries or how much is safe. A heavy week is 234 or more balls in 7 days.

| Question | Answer | Main caveat |
| --- | --- | --- |
| 1. Are heavy weeks getting more common? | No. Comparing 2015-19 with 2021-26, the share of regular bowlers with one fell from 81% to 67% in Tests, and from 80% to 71% in the County Championship | 2025 was as high as before, and the files do not show why it fell |
| 2. Are young bowlers protected? | Barely. 69% of under-23 years include a heavy week, against 76% for older bowlers | After a fair comparison the gap is 6 points, with a range from 14 fewer to 1 more, so it could be zero |
| 3. How many overs does each innings demand? | In Tests, usually 9 to 30 in the first bowling innings and 4 to 23 in the second | This is what captains asked for, not what is safe |
| 4. What pushes a bowler to the top of the range? | How long the opposition bats explains about 58% of the variation | It is only known afterwards |
| 5. How do India's Test fast bowlers compare? | No clear difference: 73% of their years include a heavy Test week, against 78% for other teams | Only 13 bowlers, and no Ranji data |

## Three points to explain in an interview

- **Compare like with like.** Question 1 measures each competition separately, because the files gain competitions over time. Mixing them could make a coverage change look like a workload change.
- **Resample bowlers, not rows.** One bowler appears in several years, so the years are not independent. Treating them as independent would make the ranges too narrow.
- **Test the weak point.** The files do not say which day a ball was bowled. Questions 1 and 2 are repeated with every ball on the first day, then on the last. The direction held each time, but for Tests with every ball on the last day, the range just includes no change.

## Files

- `q1_trend.ipynb` to `q5_india.ipynb`: one notebook per question, with code, chart and caveat
- `charts/`: the five charts as images
- `common.py`: shared loading, statistics and chart style
- `run_notebooks.py`: reruns everything in about 40 seconds. Run weeks 1 and 2 first.

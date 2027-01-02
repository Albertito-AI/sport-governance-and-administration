# Could fourteen more records change the decision?

**A ten-minute extension to [case 09](cases/09-ausplay-participation.md)**

A councillor asks for a yes or no answer before a renewal hearing. Did at least 70% of the 200 first-time entrants come back within eight weeks? The benchmark is hypothetical. The programme register in the case confirms 126 returns. One centre kept anonymous headcounts.

## Decide what can still be true

Treat each person as having one of three outcomes within the eight weeks. A return is confirmed, absence throughout the window is confirmed, or the outcome is unknown. At the outset the second group is empty.

1. Give the smallest and largest possible numbers of people who returned. How many further **distinct entrants** would need a confirmed return to establish 70%?
2. Consider two alternative follow-up reports. In the first, exactly 60 of the previously unknown entrants are confirmed to have stayed away. In the second, 61 are. The original 126 confirmed returns remain unchanged. Would the same answer still be possible in both cases?
3. A centre offers 14 anonymous visit records. Would that resolve the original question?

<details>
<summary>Check your calculations</summary>

The benchmark requires 140 people. The [worked example](atlas_assist/README.md) leaves 74 outcomes unknown. The lower limit is 126 and the upper limit is 200. That gives a range of **63% to 100%**. Confirmation of 14 more returners would establish the benchmark.

| Confirmed non-returns | Unknown outcomes | Highest possible return count | Could 70% still be reached? |
| ---: | ---: | ---: | --- |
| 60 | 14 | 140 | Yes, if all 14 returned |
| 61 | 13 | 139 | No, the maximum is 69.5% |

Fourteen visit records could refer to one person or to people already counted. They cannot establish fourteen additional returners.

</details>

## Test the rounding rule

The [boundary test](atlas_assist/check_domain.py) gives a smaller cohort. Two people return and one stays away. Would a display rounded to 67% establish that an exact 67% target was met?

**Answer.** Two thirds falls below 67%. The [calculation](atlas_assist/domain.py) rounds the required number of people upwards. Here that gives three. The confirmed absence makes the target unreachable.

Run `python3 -ISB atlas_assist/assist.py demo` from the repository root to check the opening example. Report these bounds alongside the register’s coverage. A district survey conducted by a different method cannot resolve individual returns. The wider questions of access and renewal remain for the council.

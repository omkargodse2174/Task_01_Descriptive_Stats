# Findings

*A narrative reading of the 2024 Facebook Presidential political ads dataset.*

## The shape of the data

The dataset contains 246,745 ad purchases across 40 original columns. Each row
is a single Facebook ad that mentions at least one presidential candidate,
placed by one of 4,546 distinct advertiser pages. The data is unusually clean
for a real-world political dataset: only three columns carry any missing values
at all, and none exceeds one percent (a stop time absent on 0.9% of ads, a
byline absent on 0.4%, and an audience-size estimate absent on 0.2%). Missing
data is not the story here. The structure of the value fields is.

The three fields an analyst most wants, spend, impressions, and estimated
audience size, are not stored as numbers. They are stored as ranges, written out
as stringified dictionaries such as `{'lower_bound': '200', 'upper_bound':
'299'}`. This is how Facebook publishes the figures in its Ad Library: it will
tell you an ad cost somewhere between $200 and $299, but not the exact amount.
Every dollar figure in this analysis is therefore an estimate built from the
midpoint of each range. The totals below should be read as well-grounded
approximations, not audited accounts.

## Money is concentrated at the top

Estimated spend across the whole dataset comes to roughly **$262 million**. That
money is not spread evenly. Out of 4,546 advertiser pages, the top ten account
for about **63 percent** of all spending, and the top hundred for about **89
percent**. The long tail of several thousand smaller advertisers together makes
up barely a tenth of the total.

The largest single advertiser page, by a wide margin, is the Kamala Harris
campaign at roughly $83 million, close to a third of all spend on its own. Joe
Biden's page follows at about $26 million and Donald Trump's at about $20
million. The presence of a large Biden total alongside a larger Harris total is
itself a fingerprint of the 2024 cycle: Biden was the presumptive nominee and
active advertiser for the first half of the period before withdrawing, after
which Harris became the dominant spender. Further down the list sit the expected
mix of official campaign pages, allied PACs such as Future Forward and America
PAC, and a handful of high-volume media-style pages.

## Spending is a countdown to Election Day

If you plot spend by month, the dataset tells a clean campaign story. A trickle
of activity appears as far back as 2021 and 2022, almost certainly stray or
mislabeled early ads. Real volume begins around mid-2023 and then climbs steadily
through the primary season and spring of 2024. From there the curve turns
sharply upward: about $14 million in July 2024, $35 million in August, $45
million in September, and then a spike to roughly **$85 million in October 2024**
alone. That final full month before the election accounts for nearly a third of
the entire cycle's spending. November 2024 shows only a handful of ads, because
the data ends on election day itself, November 5.

The pattern is exactly what political-advertising research predicts: campaigns
hold their money and spend it in the final weeks when persuasion and turnout
matter most and when undecided voters are actually paying attention.

## Who gets talked about

Ad *spend* by page and candidate *mentions* inside ads tell related but distinct
stories. Counting mentions across all ads, **Donald Trump is the most-mentioned
figure** (appearing in roughly 78,000 ads under "Donald Trump" plus another
22,000 as "President Trump"), ahead of Kamala Harris (about 53,000) and Joe
Biden (about 24,000, plus 16,000 as "President Biden"). Running mates JD Vance
and Tim Walz appear in the low tens of thousands, and a scattering of primary-era
figures such as Nikki Haley, Ron DeSantis, and Dean Phillips trail far behind.

The gap between spend and mentions is worth noting. Harris's campaign spent the
most, but Trump is named in the most ads. That is consistent with a race in
which one side spends heavily on its own messaging while the other side is the
constant subject of attack and contrast ads placed by many different
advertisers. The message-type flags support this: roughly 27 percent of all ads
are classified as attack ads.

## What the ads are about

Among the issue topics tagged in the data, three dominate: the **economy** (12
percent of ads), **health** (11 percent), and **social and cultural issues** (11
percent), with women's issues close behind at 8 percent. Traditional
foreign-policy, military, and technology framings are rare, each under one
percent. The 2024 Facebook air war, at least as captured here, was fought mostly
on pocketbook, healthcare, and cultural terrain rather than on foreign affairs.

## What surprised me

Two things. First, how clean the dataset is: real political data is usually a
swamp of missing fields, and this one is not. The real difficulty is not
missingness but the range-encoded value columns, which quietly punish anyone who
assumes `spend` is a number and calls `.mean()` on it. Second, the sheer
steepness of the October spike. Knowing that campaigns back-load spending is one
thing; seeing a single month absorb a third of a quarter-billion-dollar total is
another. The data makes the closing sprint of a modern campaign visible in a
single line.

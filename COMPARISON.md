# Comparison: pure Python versus pandas

Two scripts compute the same descriptive statistics on the same file. This is a
reflection on where they agreed, where they differed, and what writing the
manual version first revealed.

## Do the results agree?

Yes, once both scripts parse the range-encoded columns the same way. On the
binary topic and message-type flags, and on the derived spend, impressions, and
audience-size columns, the two scripts match to four decimal places. For example,
both report a `spend_midpoint` mean of 1,061.7914 and a standard deviation of
4,992.5607, and both report an attack-flag mean of 0.2719 with a standard
deviation of 0.4449.

The agreement is not automatic. It depends on three deliberate choices being
made identically in both scripts:

1. **Standard deviation uses the sample formula (n minus 1).** pandas
   `.describe()` uses the sample standard deviation by default. The pure Python
   `compute_numeric_stats` was written to match that, rather than the population
   formula. Had it divided by `n` instead of `n - 1`, the two scripts would have
   disagreed on every std, and the difference would have looked like a bug rather
   than a definitional choice.

2. **Missing and non-numeric values are excluded, not coerced to zero.** Both
   scripts skip a value that cannot be parsed as a number rather than treating it
   as 0. Coercing to zero would have dragged every mean downward and inflated
   every count.

3. **The bounded-dict columns are expanded identically.** Both use the same
   midpoint definition and the same safe `ast.literal_eval` parse.

## Where pure Python forced decisions pandas made silently

This is the heart of the exercise. Writing the manual version surfaced choices
that pandas would otherwise have buried:

- **Type inference.** pandas reads the CSV and assigns a dtype to each column
  before you look at anything. The pure Python script has no such luxury; it has
  to decide, explicitly, what counts as numeric. The rule it uses is strict: a
  column is numeric only if *every* non-missing sampled value parses as a number.
  That strictness is what correctly keeps the raw `spend` column, which is full of
  dict strings, out of the numeric bucket. pandas made the same call, but
  silently, and only because the dict strings happen not to parse as floats. If
  even one had, pandas might have produced a partially-numeric column without
  warning.

- **The dict columns.** pandas does not magically understand
  `{'lower_bound': '200', 'upper_bound': '299'}` either. Left alone, it treats
  that column as opaque text and simply omits it from `.describe()`'s numeric
  output. The manual script cannot omit anything by accident; the absence of a
  spend statistic would have been glaringly visible, which forced the question
  "how do I turn a range into a number?" up front rather than at the end.

- **Missing-value semantics.** In the pure Python version, deciding what strings
  count as missing (`""`, `"N/A"`, `"none"`, and so on) is a line of code you
  have to write. pandas has its own idea of NaN baked in, and it does not treat
  the string `"N/A"` as missing unless you tell it to. Writing the manual version
  makes you notice that "missing" is a definition, not a fact.

- **Currency-style strings.** The manual `try_float` strips `$` and thousands
  separators before parsing. This dataset did not actually need it, but writing
  the function made the possibility explicit, whereas pandas would have quietly
  turned a `"$1,234.56"` column into unusable text.

## What the manual version taught me about the data

Writing `pure_python_stats.py` first is what surfaced the range-encoding problem
at all. If I had opened pandas immediately, called `.describe()`, and seen spend
absent from the numeric summary, I might have shrugged and moved on, missing that
the single most important column in the dataset needed parsing before it meant
anything. The manual approach does not let you skip a column by accident, and
that is its real value: it removes the abstraction that lets you not notice.

## Where pandas clearly wins

None of the above is an argument against pandas. On 246,745 rows the pandas
script runs in a couple of seconds and the manual one takes noticeably longer;
`value_counts`, `nunique`, `.info()`, and `.describe()` replace dozens of lines
of hand-written accumulation; and grouping operations like spend-by-month or
spend-by-advertiser, which power the findings, are one line each in pandas and
would be tedious and error-prone by hand. The right workflow is the one this task
teaches: understand the mechanics by building them once, then use the library
that implements them correctly for everything after.

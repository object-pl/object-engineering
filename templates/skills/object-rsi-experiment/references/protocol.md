# Experiment protocol

An experiment starts from a result the company needs, not from a tool. For every trial, write down before it starts: the criterion of success, the side cost, how it is measured and the condition for withdrawing the change.

## Before the trial

- **Hypothesis.** One sentence that the trial can refute, for example "signals from the running session reduce the manual checks per task without increasing the number of missed blockers". A second hypothesis can ask whether the gain survives after fixes and supervision are counted.
- **Unit.** Usually one task with a fixed scope. Later attempts and fixes of the same task count with it.
- **Cohorts.** Compare like with like: tasks with and without UI separately, the same project, a similar class of difficulty. Where possible, randomise the order inside pairs of similar tasks.
- **Baseline.** Measure the current method by hand first. Then run the new method in parallel, with an independent acceptor judging both. Only after its readings are confirmed may the new method replace manual work.
- **Horizon.** A short window (for example 30 days) finds problems; a long one (for example 90 days) checks whether the gain lasts once maintenance is counted. React faster to a risk of data loss or lower quality.
- **Confounders.** Record changes of model, machine load and usage limits during the trial.
- **Rejection condition.** State in advance the result that ends the trial, for example a critical blocker missed or false activity in a control test.

## Measures

- The owner's time per accepted task is the sum of minutes actually spent on review, explanations and fixes for the whole cohort, divided by the number of accepted tasks. It is never derived from how long a task was open. With missing data or a zero denominator the result is unknown.
- Report also the share of accepted tasks, manual checks per started task, AI and maintenance cost per acceptance, missed blockers, and tasks reopened within 14 days. Mark incomplete observation windows separately.
- Savings in minutes are the number of comparable acceptances times the difference in time per acceptance, minus any extra maintenance time not counted before. Show the sample size, the missing data and the spread. Do not extrapolate one trial to the whole company.
- Synthetic tests check the logic. In real work, measure false activity, detection of blockers and the share of unknown states separately. Unknown states stay in the denominator of coverage. A running process, an open task, a saved file or silence is not evidence of work or completion.

## Decision

Keep the change when, at the long horizon, the saving is positive and quality, the share of accepted tasks and cost did not get worse. An ambiguous result means further observation. False activity in a control test or a missed critical blocker suspends automatic decisions.

## Records

Each record holds the task id, the run, the time, the kind of event and the result, with no conversation content, secrets or client data. Unknown values are `null`. A synthetic record of one task:

```json
{"issue":"X-1","project":"X","difficulty":"A","ui":true,"cohort":"manual","accepted":true,"minutes":8,"checks":1,"missed":0,"cost":null,"reopened14":null}
```

The cohorts are `manual` and `pilot`. Operational data stays in the project's own space. The tracker holds the evidence and the next step, the wiki holds the hypothesis, the limits and the decision. New hypotheses from self-reflection wait for a joint review.

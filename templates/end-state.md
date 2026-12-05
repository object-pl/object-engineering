# End state: <task title>

Tracker issue: <link>
Owner: <name>
Status: draft | agreed

## Result

<What exists when the task is done, described as the finished state. Name the services, endpoints, screens, files or data that exist, and their limits.>

## Out of scope

<What this task does not do.>

## Constraints

<Technology, performance, cost or compatibility limits the result has to respect.>

## Acceptance scenarios

Interface the acceptance tests use, including how a scenario sets up its state: <for example the HTTP API, started with fixture data through a test helper; a seed endpoint; a data file>

```gherkin
Feature: <feature>

  Scenario: <first criterion>
    Given <state>
    When <action>
    Then <observable result>
```

## Background

<Architecture options that were considered and why this one was chosen. Links to sources.>

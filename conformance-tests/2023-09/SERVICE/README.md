# SERVICE Conformance Tests

Conformance tests for the `SERVICE` extension defined in [RFC 0009 — Services](../../../rfcs/0009-service.md).

## What this extension does

`SERVICE` adds a new entity, the `<Service>` (Template Schemas §9): a long-lived process that a scheduler starts before
scheduling the Tasks in its scope, keeps READY for the lifetime of its scope apart from suspension, and stops once the
scope no longer needs it. A Step depends on a Service by listing `service: <name>` in its `dependencies` (§3.2), beside
the Steps it lists with `step` (or `dependsOn`), and a Service depends on Steps and other Services the same way.
`SERVICE` requires `ENV_PARAMS` (RFC 0010) and `EXPR`, so a Service may also request Environments and supply their
parameters with `environment:` entries. A Service Session chooses its Environments exactly as a Task Session does under
RFC 0010, among those of its own document and of the Environment Templates attached before it, with no exception for an
Environment that lists the Service: a Service whose Sessions would enter such an Environment is a cycle. A Service
publishes one or more named ports, each TCP (the default) or UDP, whose endpoint the entities that depend on it read
through the `Service.*` format-string scope.

```yaml
# Job Template (§1.1)
services: [ <Service>, ... ]                   # NEW — scope from dependencies (§9.1)
externalServices: [ <ServiceRequirement>, ... ] # NEW — external Services used directly (§9.8)
# <StepDependency> (§3.2), in a Step's, a Service's, or a Job Environment's `dependencies`
dependsOn | step: "<StepName>" | service: "<ServiceName>" | environment: ...  # one key; `service` is NEW
# Environment Template (§1.2)
services: [ <Service>, ... ]                   # NEW — external Services, scoped like inline ones
# <Environment> (§4)
dependencies: [ <StepDependency>, ... ]        # NEW — `service` entries only;
                                               #       on jobEnvironments and an
                                               #       Environment Template's environment,
                                               #       never on stepEnvironments. Every
                                               #       entity whose Sessions enter it
                                               #       depends on each listed Service, so the
                                               #       listed Service's own Sessions must
                                               #       not enter it (a cycle otherwise)
# <EnvironmentActions> (§4.3), with WRAP_ACTIONS
onWrapServiceEnter / onWrapServiceRun / onWrapServiceHealthCheck / onWrapServiceExit
```

```yaml
<Service> ::= the object:
  name: <ServiceName>                         # an <Identifier>, not `File`
  description: <Description>                  # optional
  let: <LetBindings>                          # optional (job creation)
  dependencies: [ <StepDependency>, ... ]     # optional; Steps (complete) and Services (READY) first;
                                              #   `environment:` entries; in an Environment
                                              #   Template an enabled one that does not name the
                                              #   document's own Environment gives `required: false`
  hostRequirements: <HostRequirements>        # optional
  ports: [ <ServicePort>, ... ]               # 1–10, unique names; { name, port?, protocol?: TCP | UDP }
  healthCheck: <ServiceHealthCheck>           # TCP_CONNECT (default, TCP ports only) | COMMAND | STDOUT
                                              #   readinessIntervalSeconds, readinessTimeoutSeconds,
                                              #   healthIntervalSeconds, failureThreshold
  restartPolicy: <ServiceRestartPolicy>       # maxRestarts (0), completedTasks (KEEP | RERUN;
                                              #   required when maxRestarts > 0)
  variables: <EnvironmentVariables>           # optional
  script:
    let: <LetBindings>                        # optional (service execution)
    actions: { onEnter?, onRun, onHealthCheck?, onExit? }
    embeddedFiles: [ <EmbeddedFile>, ... ]    # optional, Service.File.<name>
```

```yaml
<ServiceRequirement> ::= the object:          # Job Template only
  name: <ServiceName>                         # not also declared in `services`
  ports: [ { name: <Identifier>, protocol?: TCP | UDP }, ... ]   # 1–10, unique names
```

The **scope** of a Service declared in a Job Template is the set of Steps whose Tasks depend on it, declared in the
template's `dependencies` lists (§9.1): a Step that lists `service: X` is in X's scope; a Service that lists `service:
X` contributes its own scope, transitively; a Job Environment that lists `service: X` puts in its scope every Step whose
Sessions enter it, as RFC 0010 decides for each Step; a Service that no Step, Service, or Job Environment lists is
unused and rejected. External Services are scoped by the same rules over the combined Job; one that nothing lists is
never started. The `dependencies` of a template's Steps, Services, and Job Environments form one graph (Step→Step,
Step→Service, Service→Step, Service→Service), which must be acyclic; a Job Environment that lists X adds an edge to X
from every Step and every Service whose Sessions enter it, so a Service a Job Environment lists, directly or
transitively, cannot depend on a Step whose Sessions enter that Environment, and a Service whose Sessions enter an
Environment that lists it, with or without an `environment:` entry, is the cycle X → X. There is no exception: the
author keeps the Service out with an `ON_REQUEST` client Environment or a disabled entry on the Service.

A Step, Service, or Job Environment may reference `Service.X.<port>.port` and `.connectAddress` if and only if it lists
`service: X` in its `dependencies`; a Step's Step Environments share the Step's list, and X itself sees all three
values. The rule has no exceptions.

| Value | Type | In scope |
|---|---|---|
| `Service.<name>.<port>.port` | `int` | the declaring Service; Services, Steps (script and Step Environments), and Job Environments that list `service: <name>` in `dependencies`; a required Service follows the same rule, minus the declaring Service |
| `Service.<name>.<port>.connectAddress` | `string` | as `port` |
| `Service.<name>.<port>.bindAddress` | `string` | the declaring Service **only**; never for a required Service |
| `Service.File.<name>` | `path` | the declaring Service's script |
| `WrappedService.Name` / `.PortNames` / `.Ports` / `.BindAddresses` / `.Protocols` | `string` / `list[string]` / `list[int]` / `list[string]` / `list[string]` | the four `onWrapService*` hooks |

## RFC rules these tests verify

- **Extension gating**: `services`, `externalServices`, `dependencies` on an Environment, and the string functions
  `join_host_port`, `split_host_port`, `is_ipv4`, and `is_ipv6` require `SERVICE`; the `onWrapService*` hooks require
  both `WRAP_ACTIONS` and `SERVICE`; `SERVICE` requires `ENV_PARAMS` and `EXPR` (§9.9). `runScope`, a field of earlier
  RFC 0009 drafts, is an unknown property.
- **List shape and names** (§1.1 items 8–9, §1.2 item 6, §9 item 6, §9.2, §9.3, §9.8): 1–10 elements, unique names,
  identifiers that are not `File`; a requirement's name is not also declared inline. A `<Service>` has a closed set of
  properties; `serviceEnvironments` is rejected as an unknown property, and so are the keys `jobServices` (on either
  root) and `stepServices` (on a Step), which are not part of the schema.
- **`<StepDependency>` with `service`** (§3 item 4, §3.1, §3.2): a Step's `dependencies` may name Steps (`dependsOn` or
  `step`), Services (`service`), and Environments (`environment`) in one list; an entry gives exactly one of those keys
  (two, or none, is rejected); a Service may use `step:` too; a `service` entry must name a Service in `services` or
  `externalServices` (an unknown one is rejected), may not repeat within a list, and may name a required Service
  (satisfied when it is READY, scope unchanged; the listing is what lets the Step reference the required Service).
  Without SERVICE the `service` key is an unknown field. A Step's `name` may contain `:` as in the base specification;
  nothing is reserved (`Layer: Beauty` is a valid Step name beside a Service dependency).
- **Scope from dependencies** (§9.1): a Service listed by one Step, by two Steps, transitively through a Service that
  lists it, or by a Job Environment (every Step whose Sessions enter it) is valid, as is a Step that lists a Service it
  never references; a Service that no Step, Service, or Job Environment lists is unused and rejected, whether or not it
  has dependencies of its own, and so is one listed only by unused Services
  (`9.1--service-listed-only-by-unused-service`, which Front's own error also rejects, so the execution fixture
  `service-external-listed-only-by-unused-service-never-started` isolates the rule); list order carries no meaning, so a
  Service may depend on one listed after it.
- **Reference without dependency** (§9 visibility items 2–5, §9.9): a Step script, a Step Environment, a Service, a
  Job Environment, or an Environment Template's Environment that references `Service.X.*` without listing `service: X`
  is rejected, whether `X` is an inline or a required Service; the reference is not an implicit dependency.
- **Environment `dependencies`** (§4 item 8, §9.9): a Job Environment or an Environment Template's Environment
  may list Services in `dependencies`, every entry a `service` key naming a Service of the same document's `services`
  or, for a Job Environment of a Job Template only, of the Job Template's `externalServices`, with no duplicates; a Step
  name, an unknown Service, a duplicate, an `environment:` entry, and a list on a `stepEnvironments` entry (which
  follows its Step's list) are each rejected. The fixtures keep the listed Service's own Sessions out of the Environment
  with an `ON_REQUEST` client Environment that the Step requests, or with a disabled entry on the Service.
- **One acyclic graph** (§3.2 constraint 12, §9.9): cycles through Services only (two and three), through a Step
  and a Service (Step → Service X → Step), through a Step and two Services, and a Service that lists itself are
  rejected; so is a Service that a Job Environment lists, directly or through a Service that depends on it, and that
  depends on a Step, since the Job Environment puts every Step whose Sessions enter it in its scope. Entering an
  Environment adds edges too: a Service whose Session enters a `BY_DEFAULT` Environment that lists another Service
  depends on it (valid when acyclic, rejected when the other Service depends back on it, and fixed by making the
  Environment `ON_REQUEST`), in a Job Template and within an Environment Template; two Services whose Sessions each
  enter the other's client Environment are a cycle; and a Service whose Sessions enter an Environment that lists it is
  the cycle X → X, whether through the Environment's `activation`, in a Job Template or an Environment Template, or
  through the Service's own `environment:` entry, whether that Environment is `BY_DEFAULT` or `ON_REQUEST`. There is no
  exception for a Service's own client Environment.
  An attached Service with an empty scope has no Sessions, so a cycle that needs an edge from the Sessions of such a
  Service is not part of the graph (§1.2.2): the Job runs and neither Service starts
  (`service-external-cycle-only-through-unused-attached-services`), while the same attachment rejects the Job once the
  Step enters the Environment, which puts the Step in the Services' scope
  (`service-external-cycle-through-used-attached-services`).
- **Service `dependencies`** (§9 item 4): same shape as a Step's; a Service may depend on Steps (complete first) and on
  Services (READY first, with or without referencing their endpoints); an entry must name a Step of the template or a
  Service other than itself; in an Environment Template every entry uses the `service` key and names a Service of the
  same document, or is an `environment:` entry, which follows a Step's rules with the document in place of the Job
  Template (§1.2 item 6 constraint 5): a Step name and one that declines the document's own `ALWAYS` Environment are
  rejected; an entry may supply values to the document's own Environment
  (`1.2--service-supplies-parameters-to-own-environment`), which are checked at template validation
  (`1.2--service-own-environment-entry-undeclared-parameter`), and such an entry may not give `required: false`, as for
  a Job Environment (`1.2--service-own-environment-entry-required-false`); a disabled one may carry `parameters`, which
  are not checked, even a key the Environment does not declare, or an `enableIf` expression, as a Step's may
  (`1.2--service-disabled-environment-entry-with-parameters`, `1.2--service-environment-entry-expression-enable-if`);
  one naming another Environment is valid on its own, since it may name an earlier attachment's, but when enabled, since
  it does not name the document's own Environment, it must give `required: false`
  (`1.2--service-requests-other-environment-optional`,
  `1.2--service-requests-other-environment-without-required-false`); not empty. A Service's `environment:` entry may
  read `RawParam.*`, `Param.*`, `Job.Name`, `Job.EnvNames`, and the Service's `let`, not `Step.Name`; §3.2 constraint 7
  holds a Service as it holds a Step.
- **`externalServices`** (§1.1 item 9, §9.8, §9.8.1): a requirement makes the listed ports' `port` and `connectAddress`
  available under the inline rule: to Steps (script and Step Environments), inline Services, and Job Environments that
  list `service: <name>` in `dependencies`; a Step, inline Service, or Job Environment that references a required
  Service without listing it is rejected; never `bindAddress` or an unlisted port; an entry that nothing lists is
  rejected, like an unused inline Service; `ports` is required, 1–10, unique, names not `File`, with a `protocol` of
  `TCP` (default) or `UDP` and no port number; no other property; Job Template only.
- **`attr.worker.preemptible`** (§3.3.2.1, §3.3.3 rule 2.1): a standard attribute that any `hostRequirements` may
  require, with or without `SERVICE`, on a Step (`3.3.2--attr-worker-preemptible-on-step`) or a Service
  (`3.3.2--attr-worker-preemptible-on-service`). A host has at most one value of it, so an `allOf` of two literal values
  is rejected at template validation (`3.3.2--attr-worker-preemptible-all-of-two-values`), and requirements for it from
  several sources combine as for `attr.worker.os.family`: a Service that requires `false` and enters an Environment that
  requires `true` is rejected (`service-combined-preemptible-conflict`).
- **Environment Template root** (§1.2): `$schema` and `extensions` accepted (both from RFC 0010, "Changes that apply
  without the extension" item 4), `environment` optional, at least one of `environment` or `services`.
- **Every action inside a wrapper is wrapped** (§4.3 `WRAP_ACTIONS` constraint 6): a wrapping Environment that a Task
  Session enters defines `onWrapEnvEnter`, `onWrapTaskRun`, and `onWrapEnvExit`; one that a Service Session enters
  defines `onWrapEnvEnter`, `onWrapEnvExit`, and all four `onWrapService*` hooks, whether or not the Service's actions
  would use them. Which kinds of Session enter it follow from RFC 0010's rules, applied to Steps and Services alike. A
  hook for a kind of action that never runs inside the wrapper is permitted, so a wrapper only Steps enter may define
  the Service hooks, and a Step Environment wrapper may too. An Environment Template's wrapper is checked on its own
  only for what it defines; whether a Service Session enters it is checked at submission. A Service Session's stack
  holds at most one wrap layer.
- **Visibility rules** (§7.3.1, §9, §9.9): a Service, inline or required, visible to the scripts and Step Environments
  of the Steps that list it, to the Services that list it, and to the Job Environments that list it; `bindAddress` only
  in the declaring Service; no `Service.*` in `hostRequirements`, `<Service>.let`, a Step's `let`, an action `timeout`,
  or a cancelation method's `notifyPeriodInSeconds`, whether in a Service's action or in a Step's; `Task.*`,
  `Step.Name`, and a Step's `let` bindings never inside a Service; `Service.File.*` only in the declaring Service's
  script; types `int` / `string` / `path`.
- **Port protocol** (§9 item 6 constraint 4, §9.3 item 3, §9.9): `protocol` is `TCP` (default) or `UDP`, a
  case-sensitive literal that is not `@fmtstring`; two ports may share a `port` number only when their `protocol`
  differs.
- **Health check and restart** (§9 item 7, §9.4, §9.5, §9.9): `onHealthCheck` defined iff the type is `COMMAND`; every
  `TCP_CONNECT` port declared and TCP, 1 to 10 of them with none named twice, defaulting to every TCP port; a Service
  none of whose ports is TCP must give a `STDOUT` or `COMMAND` check, so omitting `healthCheck` or giving `TCP_CONNECT`
  on it is rejected; a `STDOUT` check rejects `readinessIntervalSeconds`, and accepts `failureThreshold` only with
  `healthIntervalSeconds`; `readinessIntervalSeconds` is accepted on `TCP_CONNECT` as well as `COMMAND`; the keys
  `readinessCheck` and `timeoutSeconds` are unknown and rejected; ranges of `port`, `readinessIntervalSeconds`,
  `readinessTimeoutSeconds`, `healthIntervalSeconds`, `failureThreshold`, `maxRestarts`; `@fmtstring` numeric fields
  (all four health-check fields included) resolved at job creation in the `<Service>.let` scope with a whole-field
  `null` meaning "not provided"; `completedTasks` is a literal enum, not `@fmtstring`, so a format string over a
  parameter is rejected at validation; `completedTasks` is required when `maxRestarts` is greater than 0 and may be
  omitted when it is 0 (§9.9).
- **Extensions are per document** (§1.2 item 3): an Environment Template's `extensions` apply to that document only, so
  an attachment that declares `SERVICE`, `ENV_PARAMS`, and `EXPR` may use `services` and the §2.2.4 host/port functions
  while the Job Template it is applied to declares no extensions.
- **Expression Language §2.2.4**: `join_host_port`, `split_host_port`, `is_ipv4`, `is_ipv6` and their signatures.
- **Host-context paths in a Service** (Expression Language, Path Format): a Service's actions, `variables`, embedded
  files and `<ServiceScript>.let` use the service host's path format, which check doesn't know, so a Service whose
  `onRun` uses a literal Windows path, and Windows-only `path()` expressions in those fields or on a path its
  `<Service>.let` computes, passes check (`9.6--service-host-context-windows-path`).
- **Service names are per document** (§1.2.2 item 3): an attached Service may share its name with a Service in the Job
  Template's `services` or in another attached Environment Template; the submission is not rejected for it unless a
  requirement names it, the Job Template's `Service.*` references resolve to its inline Service, and the runner keeps
  same-named Services from different documents distinct.
- **Submission-time checks** (§1.2.2 items 2 and 4): each requirement matches exactly one attached Service of its name
  declaring every listed port with the same protocol (no provider, two providers, a missing port, or a protocol mismatch
  rejects the Job); an attached wrapping Environment that a Service Session enters but that lacks the `onWrapService*`
  hooks, such as one from a document that does not declare `SERVICE`, is rejected; and a Service's combined host
  requirements, its own with those of the Environments its Session enters, must not conflict.
- **Lifecycle** (*How Jobs Are Run* § Services): READY before any Task of a Step in the scope, a Service READY before
  any Service that depends on it starts its Session and stopped after that Service is stopped, a Service that depends on
  Steps started only after they complete, a Service's Session spans exactly the Steps in its scope and ends when the
  last of them completes, a Service that depends on another (by listing it or by entering an Environment that lists it)
  is stopped and started again in a new Service Session when that Service begins a new Service Session, Service Sessions
  enter the Job Environments a Task Session would (by RFC 0010's rules, with the Service's own `environment:` requests,
  declines, and values), among those of the Service's own document and earlier attachments, and a Service whose Session
  enters an Environment that lists another Service starts after it, `onEnter` once per Session, `openjd_env` and
  `openjd_redacted_env` from `onEnter` reach `onRun`, `onHealthCheck`, and `onExit` (the latter setting the variable
  only with `REDACTED_ENV_VARS`, masked in the log regardless), `openjd_service_ready` honored only from `onRun`,
  `completedTasks: RERUN` vs `KEEP` on an instance failure, a ready timeout is an instance failure that cancels an
  in-flight `onHealthCheck`, the health check keeps probing after READY and `failureThreshold` consecutive failures (a
  `COMMAND` exiting non-zero, a `TCP_CONNECT` refused, a `STDOUT` heartbeat missed) make the instance UNHEALTHY, which
  is an instance failure taking the ordinary restart decision, while fewer failures change nothing and a `STDOUT` check
  without `healthIntervalSeconds` expects no heartbeat, a start failure consumes a restart and relaunches in a new
  Service Session, `maxRestarts` exhaustion fails the scope whether before or after the first Task, a FAILED or
  failed-scope Service still runs `onExit` if any of its actions ran and not otherwise, a failing `onExit` does not fail
  the scope, and wrap hooks run in place of the Service's actions with `WrappedService.*` populated.

## How these tests are designed

The RFC motivates Services with Valkey, coordinators, and caches, but none of those is needed to *test* the mechanism.
The execution tests use small python TCP listeners (`socket`, `http.server`), and one UDP datagram echo, standing in for
a service process, Tasks that connect to them and print what they received, and sentinel markers on stdout. Listeners
probed by `TCP_CONNECT` or by an `onHealthCheck` tolerate a connection that sends nothing and may close abortively,
replying only to a client that sent a request. The health-phase fixtures make a probe start failing, or a heartbeat
stop, from a Task or from the service itself once Task 1 has been answered, and keep Task 1 running long enough for
`failureThreshold` probes at `healthIntervalSeconds: 1` to elapse before Task 2 could be scheduled. The few fixtures
that need state to survive a Service Session, or to pass between Steps, use a file in the host's temp directory
(`tempfile.gettempdir()`) keyed by `Job.Name`, deleted by the Service's `onExit` or by the consuming Task, and written
so that a stale file from an aborted run makes the fixture fail rather than pass; this assumes the Service Sessions and
Task Sessions of one run share a host, as the reference runner's do. Nothing relies on a relaunch reusing the Service
Session, which the RFC leaves to the scheduler.

Fixtures that carry no `runOn` gate use `python`, the suite's portable interpreter. The `bash` wrappers (adapted from
the `WRAP_ACTIONS` suite) are gated to `runOn: [posix]`; `service-wrap-service-hooks-python` is the cross-platform
variant.

## Layout

```
SERVICE/
├── README.md                       (this file)
├── job_templates/                  # Job template validation tests
│   │  # §1.1 services / externalServices, extension gating
│   ├── 1.1--external-services-minimal.yaml
│   ├── 1.1--external-services-ten.yaml
│   ├── 1.1--schema-field-accepted.yaml
│   ├── 1.1--services-minimal.yaml
│   ├── 1.1--services-ten.yaml
│   ├── 1.1--job-services-unknown-property.invalid.yaml
│   ├── 1.1--external-services-duplicate-name.invalid.yaml
│   ├── 1.1--external-services-empty-list.invalid.yaml
│   ├── 1.1--external-services-more-than-ten.invalid.yaml
│   ├── 1.1--external-services-without-service-extension.invalid.yaml
│   ├── 1.1--service-without-env-params.invalid.yaml
│   ├── 1.1--service-without-expr-no-services.invalid.yaml
│   ├── 1.1--service-without-expr.invalid.yaml
│   ├── 1.1--services-duplicate-name.invalid.yaml
│   ├── 1.1--services-empty-list.invalid.yaml
│   ├── 1.1--services-more-than-ten.invalid.yaml
│   ├── 1.1--services-without-service-extension.invalid.yaml
│   │  # §3 no Service list on a Step; §3.1 `:` in Step names allowed; §3.2 the `service` key
│   │  # §3.3.2 attr.worker.preemptible
│   ├── 3.1--step-name-with-colon-allowed.yaml
│   ├── 3.2--service-depends-on-step-key.yaml
│   ├── 3.2--step-depends-on-step-and-service.yaml
│   ├── 3.3.2--attr-worker-preemptible-on-service.yaml
│   ├── 3.3.2--attr-worker-preemptible-on-step.yaml
│   ├── 3--step-services-unknown-property.invalid.yaml
│   ├── 3.2--service-key-without-service-extension.invalid.yaml
│   ├── 3.2--step-dependency-both-keys.invalid.yaml
│   ├── 3.2--step-dependency-no-keys.invalid.yaml
│   ├── 3.2--step-dependency-service-and-environment-keys.invalid.yaml
│   ├── 3.2--step-depends-on-same-service-twice.invalid.yaml
│   ├── 3.2--step-depends-on-unknown-service.invalid.yaml
│   ├── 3.3.2--attr-worker-preemptible-all-of-two-values.invalid.yaml
│   │  # §4 Environment dependencies, keeping the listed Service out, graph edges
│   ├── 4--environment-dependencies-service-form.yaml
│   ├── 4--environment-dependency-without-reference.yaml
│   ├── 4--environment-without-dependencies-alongside-service.yaml
│   ├── 4--environment-references-listed-service-value.yaml
│   ├── 4--on-request-client-environment-breaks-cycle.yaml
│   ├── 4--service-enters-environment-listing-other-service.yaml
│   ├── 4--step-environment-references-service.yaml
│   ├── 4--environment-dependencies-duplicate.invalid.yaml
│   ├── 4--environment-dependencies-environment-entry.invalid.yaml
│   ├── 4--environment-dependencies-step-name.invalid.yaml
│   ├── 4--environment-dependencies-unknown-service.invalid.yaml
│   ├── 4--environment-edge-cycle.invalid.yaml
│   ├── 4--run-scope-not-a-property.invalid.yaml
│   ├── 4--service-enters-by-default-environment-that-lists-it.invalid.yaml
│   ├── 4--service-requests-by-default-environment-that-lists-it.invalid.yaml
│   ├── 4--environment-references-service-without-dependency.invalid.yaml
│   ├── 4--service-requests-on-request-environment-that-lists-it.invalid.yaml
│   ├── 4--step-environment-dependencies.invalid.yaml
│   ├── 4--two-services-enter-each-others-client-environment.invalid.yaml
│   │  # §4.3 every action inside a wrapper is wrapped; §4.3.1 WrappedService.*
│   ├── 4.3--non-wrapping-environment-not-subject-to-rule.yaml
│   ├── 4.3--wrap-entered-by-steps-seven-hooks-permitted.yaml
│   ├── 4.3--wrap-seven-hooks.yaml
│   ├── 4.3--wrap-entered-by-services-only-six-hooks.yaml
│   ├── 4.3--wrap-entered-by-steps-only-three-hooks.yaml
│   ├── 4.3--wrap-step-environment-three-hooks.yaml
│   ├── 4.3--wrap-step-environment-with-service-hooks-permitted.yaml
│   ├── 4.3.1--wrapped-action-in-service-hooks.yaml
│   ├── 4.3.1--wrapped-service-in-service-hooks.yaml
│   ├── 4.3.1--wrapped-service-lists-type-check.yaml
│   ├── 4.3--service-hooks-without-service-extension.invalid.yaml
│   ├── 4.3--service-hooks-without-wrap-actions.invalid.yaml
│   ├── 4.3--wrap-entered-by-service-missing-service-hooks.invalid.yaml
│   ├── 4.3--wrap-entered-by-steps-missing-task-hook.invalid.yaml
│   ├── 4.3--wrap-entered-by-service-missing-env-hooks.invalid.yaml
│   ├── 4.3--wrap-entered-by-service-missing-one-service-hook.invalid.yaml
│   ├── 4.3.1--wrapped-env-in-service-hook.invalid.yaml
│   ├── 4.3.1--wrapped-service-in-env-enter-hook.invalid.yaml
│   ├── 4.3.1--wrapped-service-in-own-on-enter.invalid.yaml
│   ├── 4.3.1--wrapped-service-in-task-hook.invalid.yaml
│   ├── 4.3.1--wrapped-service-ports-not-strings.invalid.yaml
│   ├── 4.3.1--wrapped-step-in-service-hook.invalid.yaml
│   │  # §7.3.1 / §9 visibility rules
│   ├── 7.3.1--bind-address-in-own-service.yaml
│   ├── 7.3.1--service-dependency-chain-three.yaml
│   ├── 7.3.1--service-depends-on-earlier-service.yaml
│   ├── 7.3.1--service-depends-on-later-service.yaml
│   ├── 7.3.1--service-file-in-declaring-service.yaml
│   ├── 7.3.1--service-let-sees-params-and-job-name.yaml
│   ├── 7.3.1--service-port-int-arithmetic-type-checks.yaml
│   ├── 7.3.1--service-value-types.yaml
│   ├── 7.3.1--step-environment-sees-services.yaml
│   ├── 7.3.1--step-script-sees-service.yaml
│   ├── 7.3.1--bind-address-in-other-service.invalid.yaml
│   ├── 7.3.1--bind-address-in-step-script.invalid.yaml
│   ├── 7.3.1--bind-address-in-job-environment.invalid.yaml
│   ├── 7.3.1--service-connect-address-is-string-plus-int-type-error.invalid.yaml
│   ├── 7.3.1--service-file-in-step-script.invalid.yaml
│   ├── 7.3.1--service-file-of-other-service.invalid.yaml
│   ├── 7.3.1--service-in-service-host-requirements.invalid.yaml
│   ├── 7.3.1--service-in-service-let.invalid.yaml
│   ├── 7.3.1--service-in-step-action-timeout.invalid.yaml
│   ├── 7.3.1--service-in-step-host-requirements.invalid.yaml
│   ├── 7.3.1--service-port-is-int-string-method-type-error.invalid.yaml
│   ├── 7.3.1--service-port-plus-string.invalid.yaml
│   ├── 7.3.1--session-in-service-let.invalid.yaml
│   ├── 7.3.1--step-let-not-available-in-service.invalid.yaml
│   ├── 7.3.1--step-let-references-service.invalid.yaml
│   ├── 7.3.1--step-name-in-service.invalid.yaml
│   ├── 7.3.1--task-param-in-service.invalid.yaml
│   ├── 7.3.1--task-values-in-service.invalid.yaml
│   ├── 7.3.1--undeclared-port.invalid.yaml
│   ├── 7.3.1--undeclared-service.invalid.yaml
│   │  # Expression Language §2.2.4 host/port functions
│   ├── expr2.2.4--join-host-port-with-service.yaml
│   ├── expr2.2.4--is-ipv4-requires-service-extension.invalid.yaml
│   ├── expr2.2.4--is-ipv6-on-int.invalid.yaml
│   ├── expr2.2.4--is-ipv6-requires-service-extension.invalid.yaml
│   ├── expr2.2.4--join-host-port-requires-service-extension.invalid.yaml
│   ├── expr2.2.4--join-host-port-string-port.invalid.yaml
│   │  # Expression Language §2.2.6 repr_sh of integers
│   ├── expr2.2.6--repr-sh-int-requires-service-extension.invalid.yaml
│   ├── expr2.2.4--join-host-port-swapped-arguments.invalid.yaml
│   ├── expr2.2.4--split-host-port-requires-service-extension.invalid.yaml
│   │  # §9 <Service> structure and dependencies
│   ├── 9--dependencies-on-service.yaml
│   ├── 9--dependencies-on-step.yaml
│   ├── 9--dependencies-two-steps.yaml
│   ├── 9--ports-ten.yaml
│   ├── 9--service-all-fields.yaml
│   ├── 9--service-environment-entry-scopes.yaml
│   ├── 9--service-supplies-required-environment-parameter.yaml
│   ├── 9--dependencies-cycle-step-service-service-step.invalid.yaml
│   ├── 9--dependencies-cycle-step-service-step.invalid.yaml
│   ├── 9--dependencies-cycle-via-job-environment-scope-transitive.invalid.yaml
│   ├── 9--dependencies-cycle-via-job-environment-scope.invalid.yaml
│   ├── 9--dependencies-empty.invalid.yaml
│   ├── 9--dependencies-on-self.invalid.yaml
│   ├── 9--dependencies-on-unknown-service.invalid.yaml
│   ├── 9--dependencies-unknown-step.invalid.yaml
│   ├── 9--ports-duplicate-name.invalid.yaml
│   ├── 9--ports-empty.invalid.yaml
│   ├── 9--ports-more-than-ten.invalid.yaml
│   ├── 9--service-environment-entry-step-name.invalid.yaml
│   ├── 9--service-environments-not-a-property.invalid.yaml
│   ├── 9--service-in-service-action-notify-period.invalid.yaml
│   ├── 9--service-in-step-action-notify-period.invalid.yaml
│   ├── 9--service-missing-on-run.invalid.yaml
│   ├── 9--service-missing-ports.invalid.yaml
│   ├── 9--service-must-supply-required-environment-parameter.invalid.yaml
│   ├── 9--service-unknown-field.invalid.yaml
│   │  # §9.1 scope from dependencies
│   ├── 9.1--scope-one-step-by-dependency.yaml
│   ├── 9.1--scope-via-job-environment-dependency.yaml
│   ├── 9.1--scope-via-on-request-environment.yaml
│   ├── 9.1--service-depended-on-by-two-steps.yaml
│   ├── 9.1--step-depends-on-service-without-reference.yaml
│   ├── 9.1--transitive-scope-via-dependent-service.yaml
│   ├── 9.1--service-dependency-cycle-three.invalid.yaml
│   ├── 9.1--service-dependency-cycle.invalid.yaml
│   ├── 9.1--service-listed-only-by-unused-service.invalid.yaml
│   ├── 9.1--service-references-service-without-dependency.invalid.yaml
│   ├── 9.1--step-environment-references-service-without-dependency.invalid.yaml
│   ├── 9.1--step-script-references-service-without-dependency.invalid.yaml
│   ├── 9.1--unused-service-via-unrequested-environment.invalid.yaml
│   ├── 9.1--unused-service-with-own-dependencies.invalid.yaml
│   ├── 9.1--unused-service.invalid.yaml
│   │  # §9.2–§9.7 <ServiceName>, <ServicePort>, health, restart, script, actions
│   ├── 9.2--service-name-underscore-identifier.yaml
│   ├── 9.3--numeric-fields-from-param.yaml
│   ├── 9.3--port-arithmetic-on-literals-in-range.yaml
│   ├── 9.3--port-explicit-number.yaml
│   ├── 9.3--port-protocol-mixed-default-health-check.yaml
│   ├── 9.3--port-protocol-mixed-tcp-connect-names-tcp-port.yaml
│   ├── 9.3--port-protocol-same-number-tcp-and-udp.yaml
│   ├── 9.3--port-protocol-tcp-explicit.yaml
│   ├── 9.3--port-protocol-udp-with-stdout-health-check.yaml
│   ├── 9.4--health-command.yaml
│   ├── 9.4--health-numeric-fields-from-param.yaml
│   ├── 9.4--health-stdout-heartbeat-interval.yaml
│   ├── 9.4--health-stdout.yaml
│   ├── 9.4--health-tcp-connect-default-ports.yaml
│   ├── 9.4--health-tcp-connect-ports.yaml
│   ├── 9.4--health-tcp-connect-with-readiness-interval.yaml
│   ├── 9.5--max-restarts-zero-without-completed-tasks.yaml
│   ├── 9.5--restart-policy-keep.yaml
│   ├── 9.5--restart-policy-max-restarts-zero-explicit.yaml
│   ├── 9.6--script-let-requires-expr.yaml
│   ├── 9.6--service-host-context-windows-path.yaml
│   ├── 9.7--service-actions-all-four.yaml
│   ├── 9.2--service-name-file.invalid.yaml
│   ├── 9.2--service-name-leading-digit.invalid.yaml
│   ├── 9.2--service-name-not-identifier.invalid.yaml
│   ├── 9.3--numeric-field-constant-out-of-range.invalid.yaml
│   ├── 9.3--numeric-field-references-service.invalid.yaml
│   ├── 9.3--numeric-field-references-session.invalid.yaml
│   ├── 9.3--port-above-range.invalid.yaml
│   ├── 9.3--port-arithmetic-on-literals-out-of-range.invalid.yaml
│   ├── 9.3--port-let-bound-out-of-range.invalid.yaml
│   ├── 9.3--port-name-file.invalid.yaml
│   ├── 9.3--port-name-not-identifier.invalid.yaml
│   ├── 9.3--port-not-integer.invalid.yaml
│   ├── 9.3--port-protocol-all-udp-default-health-check.invalid.yaml
│   ├── 9.3--port-protocol-all-udp-tcp-connect.invalid.yaml
│   ├── 9.3--port-protocol-lowercase.invalid.yaml
│   ├── 9.3--port-protocol-not-string.invalid.yaml
│   ├── 9.3--port-protocol-same-number-same-protocol.invalid.yaml
│   ├── 9.3--port-protocol-same-number-udp-twice.invalid.yaml
│   ├── 9.3--port-protocol-tcp-connect-names-udp-port.invalid.yaml
│   ├── 9.3--port-protocol-unknown-value.invalid.yaml
│   ├── 9.3--port-zero.invalid.yaml
│   ├── 9.4--health-command-readiness-interval-zero.invalid.yaml
│   ├── 9.4--health-command-without-on-health-check.invalid.yaml
│   ├── 9.4--health-default-with-on-health-check.invalid.yaml
│   ├── 9.4--health-missing-type.invalid.yaml
│   ├── 9.4--health-old-readiness-check-key.invalid.yaml
│   ├── 9.4--health-old-timeout-seconds-key.invalid.yaml
│   ├── 9.4--health-readiness-timeout-zero.invalid.yaml
│   ├── 9.4--health-stdout-failure-threshold-without-interval.invalid.yaml
│   ├── 9.4--health-stdout-readiness-interval.invalid.yaml
│   ├── 9.4--health-stdout-with-on-health-check.invalid.yaml
│   ├── 9.4--health-stdout-with-ports.invalid.yaml
│   ├── 9.4--health-tcp-connect-empty-ports.invalid.yaml
│   ├── 9.4--health-tcp-connect-repeated-port.invalid.yaml
│   ├── 9.4--health-tcp-connect-too-many-ports.invalid.yaml
│   ├── 9.4--health-tcp-connect-undeclared-port.invalid.yaml
│   ├── 9.4--health-unknown-type.invalid.yaml
│   ├── 9.5--completed-tasks-format-string.invalid.yaml
│   ├── 9.5--completed-tasks-lowercase.invalid.yaml
│   ├── 9.5--completed-tasks-unknown.invalid.yaml
│   ├── 9.5--max-restarts-negative.invalid.yaml
│   ├── 9.5--max-restarts-not-integer.invalid.yaml
│   ├── 9.5--max-restarts-without-completed-tasks.invalid.yaml
│   ├── 9.6--embedded-files-empty.invalid.yaml
│   ├── 9.6--script-let-duplicate-name.invalid.yaml
│   ├── 9.6--service-let-shadows-script-let.invalid.yaml
│   ├── 9.7--service-action-empty-command.invalid.yaml
│   ├── 9.7--service-actions-unknown-action.invalid.yaml
│   │  # §9.8 <ServiceRequirement>
│   ├── 9.8--job-environment-references-required-service.yaml
│   ├── 9.8--required-port-protocol-udp.yaml
│   ├── 9.8--required-service-in-inline-service.yaml
│   ├── 9.8--required-service-in-job-environment.yaml
│   ├── 9.8--step-depends-on-required-service.yaml
│   ├── 9.8--external-service-unused.invalid.yaml
│   ├── 9.8--required-name-also-declared-inline.invalid.yaml
│   ├── 9.8--required-name-file.invalid.yaml
│   ├── 9.8--required-name-not-identifier.invalid.yaml
│   ├── 9.8--required-port-name-file.invalid.yaml
│   ├── 9.8--required-port-protocol-unknown.invalid.yaml
│   ├── 9.8--required-port-with-number.invalid.yaml
│   ├── 9.8--required-ports-duplicate-name.invalid.yaml
│   ├── 9.8--required-ports-empty.invalid.yaml
│   ├── 9.8--required-ports-missing.invalid.yaml
│   ├── 9.8--required-ports-more-than-ten.invalid.yaml
│   ├── 9.8--required-service-bind-address.invalid.yaml
│   ├── 9.8--required-service-in-host-requirements.invalid.yaml
│   ├── 9.8--required-service-undeclared-port.invalid.yaml
│   ├── 9.8--required-service-unknown-field.invalid.yaml
│   ├── 9.8--service-references-required-service-without-dependency.invalid.yaml
│   └── 9.8--step-references-required-service-without-dependency.invalid.yaml
├── env_templates/                  # Environment template validation tests
│   │  # §1.2 root, §1.2.2 Services from Environment Templates
│   ├── 1.2--environment-references-listed-service.yaml
│   ├── 1.2--environment-depends-on-service.yaml
│   ├── 1.2--environment-only-no-extensions.yaml
│   ├── 1.2--schema-field-accepted.yaml
│   ├── 1.2--schema-field-with-services.yaml
│   ├── 1.2--service-depends-on-earlier-service.yaml
│   ├── 1.2--service-depends-on-later-service.yaml
│   ├── 1.2--service-depends-on-service.yaml
│   ├── 1.2--service-disabled-entry-names-other-environment.yaml
│   ├── 1.2--service-disabled-environment-entry-with-parameters.yaml
│   ├── 1.2--service-environment-entry-expression-enable-if.yaml
│   ├── 1.2--service-references-job-name.yaml
│   ├── 1.2--service-requests-other-environment-optional.yaml
│   ├── 1.2--service-supplies-parameters-to-own-environment.yaml
│   ├── 1.2--services-and-environment.yaml
│   ├── 1.2--services-only.yaml
│   ├── 1.2--environment-depends-on-step-name.invalid.yaml
│   ├── 1.2--environment-edge-cycle.invalid.yaml
│   ├── 1.2--environment-only-references-service.invalid.yaml
│   ├── 1.2--environment-references-bind-address.invalid.yaml
│   ├── 1.2--environment-references-service-without-dependency.invalid.yaml
│   ├── 1.2--environment-references-undeclared-service.invalid.yaml
│   ├── 1.2--job-services-unknown-property.invalid.yaml
│   ├── 1.2--neither-environment-nor-services-no-extensions.invalid.yaml
│   ├── 1.2--neither-environment-nor-services.invalid.yaml
│   ├── 1.2--external-services-not-permitted.invalid.yaml
│   ├── 1.2--service-declines-own-always-environment.invalid.yaml
│   ├── 1.2--service-dependency-cycle.invalid.yaml
│   ├── 1.2--service-dependency-on-step-not-permitted.invalid.yaml
│   ├── 1.2--service-depends-on-unknown-service.invalid.yaml
│   ├── 1.2--service-enters-own-environment-that-lists-it.invalid.yaml
│   ├── 1.2--service-in-environment-template-missing-on-run.invalid.yaml
│   ├── 1.2--service-own-environment-entry-required-false.invalid.yaml
│   ├── 1.2--service-own-environment-entry-undeclared-parameter.invalid.yaml
│   ├── 1.2--service-references-service-without-dependency.invalid.yaml
│   ├── 1.2--service-references-step-name.invalid.yaml
│   ├── 1.2--service-requests-other-environment-without-required-false.invalid.yaml
│   ├── 1.2--service-without-expr.invalid.yaml
│   ├── 1.2--services-duplicate-name.invalid.yaml
│   ├── 1.2--services-empty-list-with-environment.invalid.yaml
│   ├── 1.2--services-empty-list.invalid.yaml
│   ├── 1.2--services-more-than-ten.invalid.yaml
│   ├── 1.2--services-without-service-extension.invalid.yaml
│   │  # §4.3 / §4.3.1 wrap hooks
│   ├── 4.3--rfc0008-three-hooks-without-service-unchanged.yaml
│   ├── 4.3--services-and-wrapping-environment-compose.yaml
│   ├── 4.3--wrap-seven-hooks.yaml
│   ├── 4.3--wrap-on-request-six-hooks.yaml
│   ├── 4.3--wrap-three-hooks-with-service-extension.yaml
│   ├── 4.3.1--wrapped-service-in-service-hook-timing-fields.yaml
│   ├── 4.3.1--wrapped-service-in-service-hooks.yaml
│   ├── 4.3--service-hooks-without-service-extension.invalid.yaml
│   ├── 4.3--service-hooks-without-wrap-actions.invalid.yaml
│   ├── 4.3.1--wrapped-service-in-embedded-file.invalid.yaml
│   ├── 4.3.1--wrapped-service-in-env-exit-hook.invalid.yaml
│   ├── 4.3.1--wrapped-step-in-service-hook-timeout.invalid.yaml
│   │  # Expression Language §2.2.4 host/port functions gated on SERVICE
│   └── expr2.2.4--join-host-port-requires-service-extension.invalid.yaml
└── jobs/                           # End-to-end execution tests
    │  # Health checks before READY and the Service.* scope
    ├── service-command-health-check.test.yaml
    ├── service-dependency-chain.test.yaml
    ├── service-file-embedded.test.yaml
    ├── service-host-port-functions.test.yaml
    ├── service-join-host-port-url.test.yaml
    ├── service-let-bindings-resolve.test.yaml
    ├── service-repr-sh-int.test.yaml
    ├── service-numeric-fields-from-param.test.yaml
    ├── service-ready-message-only-from-on-run.test.yaml
    ├── service-stdout-health-check.test.yaml
    ├── service-tcp-connect.test.yaml
    ├── service-udp-port-echo.test.yaml
    │  # Scope from dependencies
    ├── service-dependencies-starts-after-step.test.yaml
    ├── service-dependency-without-reference.test.yaml
    ├── service-client-environment-exits-before-service-stops.test.yaml
    ├── service-client-environment-not-entered-by-its-service.test.yaml
    ├── service-scope-one-step-each.test.yaml
    ├── service-scope-stopped-before-dependent-step.test.yaml
    ├── service-scope-transitive-via-dependent-service.test.yaml
    ├── service-scope-two-of-three-steps-state-persists.test.yaml
    ├── service-scope-via-job-environment-dependency.test.yaml
    │  # The Service Session
    ├── service-action-messages.test.yaml
    ├── service-environments-follow-activation.test.yaml
    ├── service-environment-disabled-for-service.test.yaml
    ├── service-disabled-entry-for-pre-extension-environment.test.yaml
    ├── service-enters-environment-listing-other-service.test.yaml
    ├── service-health-check-invocations-never-overlap.test.yaml
    ├── service-on-enter-openjd-env-reaches-health-check.test.yaml
    ├── service-on-enter-openjd-env-reaches-on-run.test.yaml
    ├── service-on-enter-openjd-fail-exit-zero-is-start-failure.test.yaml
    ├── service-on-enter-openjd-redacted-env-with-extension.test.yaml
    ├── service-on-enter-openjd-redacted-env-without-extension.test.yaml
    ├── service-on-enter-timeout-is-start-failure.test.yaml
    ├── service-on-exit-failure-does-not-fail-scope.test.yaml
    ├── service-on-exit-runs-after-task-failure.test.yaml
    ├── service-on-run-openjd-fail-cancels-and-relaunches.test.yaml
    ├── service-path-mapping-on-service-host.test.yaml
    ├── service-probe-after-on-run-exit-does-not-make-ready.test.yaml
    ├── service-session-is-its-own-session.test.yaml
    ├── service-supplies-environment-parameters.test.yaml
    ├── service-stop-order-dependent-service-stopped-first.test.yaml
    │  # External Services (§1.2.2) and externalServices (§9.8)
    ├── service-external-client-environment-uses-service-functions.test.yaml
    ├── service-external-cycle-only-through-unused-attached-services.test.yaml
    ├── service-external-declines-ambiguous-earlier-environments.test.yaml
    ├── service-external-declines-earlier-attachment-environment.test.yaml
    ├── service-external-declines-earlier-attachment-wrapper.test.yaml
    ├── service-external-disabled-entry-for-ambiguous-pre-extension-environments.test.yaml
    ├── service-external-disabled-entry-for-earlier-on-request-environment.test.yaml
    ├── service-external-disabled-entry-for-pre-extension-environment.test.yaml
    ├── service-external-disabled-entry-matching-nothing-ignored.test.yaml
    ├── service-external-enters-only-earlier-documents-environments.test.yaml
    ├── service-external-listed-only-by-unused-service-never-started.test.yaml
    ├── service-external-optional-request-without-attachment.test.yaml
    ├── service-external-reaches-earlier-attachment-service-through-client-environment.test.yaml
    ├── service-external-own-environment-hides-earlier-same-name.test.yaml
    ├── service-external-parameter-override.test.yaml
    ├── service-external-requests-earlier-attachment-environment.test.yaml
    ├── service-external-same-name-as-inline-service.test.yaml
    ├── service-external-same-name-both-consumed.test.yaml
    ├── service-external-same-name-in-two-attachments.test.yaml
    ├── service-external-services-only-attachment.test.yaml
    ├── service-external-supplies-parameters-to-own-environment.test.yaml
    ├── service-external-unused-service-entry-values-unchecked.test.yaml
    ├── service-external-unused-service-missing-parameter-unchecked.test.yaml
    ├── service-external-unused-service-own-environment-missing-parameter-unchecked.test.yaml
    ├── service-external-unused-service-own-environment-entry-job-creation-value-unchecked.test.yaml
    ├── service-external-unused-service-own-environment-entry-undeclared-key-unchecked.test.yaml
    ├── service-external-unused-service-own-host-requirements-unresolved.test.yaml
    ├── service-external-client-environment.test.yaml
    ├── service-required-in-job-environment.test.yaml
    ├── service-required-satisfied-by-attachment.test.yaml
    │  # Failure and restart
    ├── service-dependent-restarts-when-upstream-gets-new-session.test.yaml
    ├── service-dependent-without-completed-tasks-reruns-its-scope.test.yaml
    ├── service-keep-max-restarts-exhausted-mid-scope.test.yaml
    ├── service-keep-relaunch.test.yaml
    ├── service-listing-a-failed-step-is-never-started.test.yaml
    ├── service-max-restarts-exhausted-task-never-runs.test.yaml
    ├── service-new-session-ends-client-sessions.test.yaml
    ├── service-readiness-timeout-fails-scope.test.yaml
    ├── service-rerun-relaunch.test.yaml
    ├── service-rerun-reruns-dependent-step.test.yaml
    ├── service-rerun-restarts-service-listing-returned-step.test.yaml
    ├── service-rerun-restarts-stopped-service-of-returned-step.test.yaml
    ├── service-start-failure-no-restarts-on-exit-not-run.test.yaml
    ├── service-start-failure-relaunches-in-new-session.test.yaml
    │  # Health checks after READY
    ├── service-health-command-fails-after-ready-relaunches.test.yaml
    ├── service-health-stdout-heartbeat-missed.test.yaml
    ├── service-health-stdout-no-heartbeat-configured.test.yaml
    ├── service-health-tcp-port-closed-while-process-hangs.test.yaml
    ├── service-health-threshold-tolerates-blips.test.yaml
    │  # WRAP_ACTIONS composition
    ├── service-wrap-env-hooks-wrap-inner-environment-in-service-session.test.yaml
    ├── service-wrap-service-enter-hook-failure-is-start-failure.test.yaml
    ├── service-wrap-service-health-check-hook-failure-is-failed-probe.test.yaml
    ├── service-wrap-service-hooks-python.test.yaml
    ├── service-wrap-service-scoped-hooks.test.yaml
    ├── service-wrapper-on-request-for-steps-with-service.test.yaml
    │  # Runs the runner must reject
    ├── service-combined-host-requirements-conflict.invalid.test.yaml
    ├── service-combined-preemptible-conflict.invalid.test.yaml
    ├── service-entry-supplies-parameters-to-environment-without-definitions.invalid.test.yaml
    ├── service-external-enabled-request-without-required-false.invalid.test.yaml
    ├── service-external-cycle-through-used-attached-services.invalid.test.yaml
    ├── service-external-declines-ambiguous-earlier-always-environment.invalid.test.yaml
    ├── service-external-declines-earlier-attachment-always-environment.invalid.test.yaml
    ├── service-external-disabled-entry-for-pre-extension-wrapper.invalid.test.yaml
    ├── service-external-request-undeclared-parameter.invalid.test.yaml
    ├── service-external-unused-service-enable-if-error-reported.invalid.test.yaml
    ├── service-external-unused-service-enabled-request-without-required-false.invalid.test.yaml
    ├── service-external-unused-service-entry-values-checked-when-listed.invalid.test.yaml
    ├── service-external-unused-service-max-restarts-negative.invalid.test.yaml
    ├── service-external-unused-service-missing-parameter-checked-when-listed.invalid.test.yaml
    ├── service-external-unused-service-own-environment-missing-parameter-checked-when-listed.invalid.test.yaml
    ├── service-external-unused-service-own-environment-entry-literal-value-rejected.invalid.test.yaml
    ├── service-external-unused-service-own-environment-entry-undeclared-key-checked-when-listed.invalid.test.yaml
    ├── service-external-unused-service-own-host-requirements-resolved-when-listed.invalid.test.yaml
    ├── service-max-restarts-exhausted.invalid.test.yaml
    ├── service-max-restarts-from-param-negative.invalid.test.yaml
    ├── service-port-from-param-out-of-range.invalid.test.yaml
    ├── service-port-from-string-param-not-integer.invalid.test.yaml
    ├── service-required-no-provider.invalid.test.yaml
    ├── service-required-protocol-mismatch.invalid.test.yaml
    ├── service-required-provider-missing-port.invalid.test.yaml
    ├── service-required-two-providers.invalid.test.yaml
    ├── service-scope-unused-service.invalid.test.yaml
    ├── service-split-host-port-malformed-bracket.invalid.test.yaml
    ├── service-without-expr.invalid.test.yaml
    ├── service-without-extension.invalid.test.yaml
    ├── service-wrapper-three-hooks-entered-by-service.invalid.test.yaml
    └── service-wrapper-without-service-declaration.invalid.test.yaml
```

## Semantics tested by the execution fixtures

- **Readiness gating** (*How Jobs Are Run* Service lifecycle constraint 3): no Task of a Step that lists `service:
  <name>` in its `dependencies` runs before that Service is READY, under each of the three checks — `TCP_CONNECT`
  (`service-tcp-connect`), `STDOUT` (`service-stdout-health-check`), and `COMMAND` with `onHealthCheck` running
  concurrently with `onRun` (`service-command-health-check`). `openjd_service_ready` is honored only from `onRun`
  (`service-ready-message-only-from-on-run`). A `protocol: UDP` port is bound by a datagram listener that signals
  readiness through `STDOUT`, and the Task reaches it through the same `connectAddress` and `port` values a TCP port
  carries (`service-udp-port-echo`).
- **Start ordering** (constraint 2): a Service that depends on another (`service: Back`) starts only once that Service
  is READY, and may read its endpoint (`service-dependency-chain`).
- **Stop ordering** (constraint 4): a Service that depends on another is stopped first, so its `onExit` can still reach
  the upstream Service (`service-stop-order-dependent-service-stopped-first`). That fixture covers the order when a
  scope completes. After an instance or start failure the order does not apply: the failed Service's Session ends at
  once, and its dependents are stopped afterwards (Service failure and restart step 8), or stop as their scopes fail
  when it is FAILED (step 4).
- **Scope from dependencies** (§9.1; How Jobs Are Run Service lifecycle constraints 3, 4, 6, and 7): a Service that one
  Step lists is stopped, and its `onExit` run, once that Step completes, while a dependent Step outside the scope runs
  without the Service and is not ordered after its `onExit` (`service-scope-stopped-before-dependent-step`); two
  Services each listed by one Step are each scoped to their Step (`service-scope-one-step-each`); a Service listed by
  two of three Steps persists across them, holding state written by one for the other to read, and is stopped before the
  third Step, which does not list it, runs (`service-scope-two-of-three-steps-state-persists`); a Service listed only by
  a Job Environment's `dependencies` is up for every Step through that dependency alone, with the Tasks reading the
  variables the Environment set, and outlives them all (`service-scope-via-job-environment-dependency`); a Service
  listed only by another Service has that Service's scope, is READY before it starts, and is stopped after it
  (`service-scope-transitive-via-dependent-service`); a Step that lists a Service it never references is in its scope,
  so the Service is READY before the Task and stopped after it (`service-dependency-without-reference`); a Service that
  no Step, Service, or Job Environment lists is rejected before the Job is created (`service-scope-unused-service`).
  When a scope completes, a Session still inside a client Environment that lists the Service exits it first, so the
  Environment's `onExit` still reaches the Service and runs before the Service's own `onExit`
  (`service-client-environment-exits-before-service-stops`; constraint 6).
- **Service `dependencies`** (§9 item 4; How Jobs Are Run Service lifecycle constraint 2): a Service that depends on a
  Step is not started until the Step has completed, and then serves the Step's output to the Step that depends on it
  (`service-dependencies-starts-after-step`).
- **The listed Service stays out** (§4 item 8): a Service that declines its `BY_DEFAULT` client Environment with a
  disabled entry runs without it, while Task Sessions enter it and an Environment that lists nothing is entered in the
  Service Session too (`service-client-environment-not-entered-by-its-service`). A Service whose Session enters an
  Environment that lists another Service starts after it, with the Environment's variables set from its endpoint
  (`service-enters-environment-listing-other-service`).
- **`Service.File.*` and `let`**: embedded files materialize into the Service Session and resolve through
  `<ServiceScript>.let`; `<Service>.let` resolves `Param.*`, `Job.Name`, and `Job.EnvNames` (`service-file-embedded`,
  `service-let-bindings-resolve`).
- **`join_host_port`** composes a URL authority from `connectAddress` and `port` (`service-join-host-port-url`); the
  four host and port functions give the Expression Language's results on literal inputs, including IPv6 bracketing, an
  already-bracketed host, a zone identifier, `null` for a value with no port, and each `is_ipv4` and `is_ipv6` value
  (`service-host-port-functions`), and `split_host_port` of malformed brackets is an error
  (`service-split-host-port-malformed-bracket`);
  **`repr_sh`** of an `int` or `list[int]` is the decimal form, space-joined for a list, so a port or
  `WrappedService.Ports` needs no `string()` (`service-repr-sh-int`; without `SERVICE` the call is a type error,
  `expr2.2.6--repr-sh-int-requires-service-extension.invalid`).
- **Numeric `@fmtstring` fields** resolve at job creation; a whole-field `null` leaves the port to the scheduler;
  out-of-range or non-integer resolutions are rejected at job creation (`service-numeric-fields-from-param`,
  `service-port-from-param-out-of-range`, `service-port-from-string-param-not-integer`,
  `service-max-restarts-from-param-negative`).
- **A Session of its own**: `Session.WorkingDirectory` is the Service Session's, distinct from the Task's;
  `OPENJD_SESSION_WORKING_DIR` is set (`service-session-is-its-own-session`). It receives path mapping rules for the
  service host, so a `PATH` Job Parameter in a Service's `variables` and actions is mapped there
  (`service-path-mapping-on-service-host`).
- **Environments by RFC 0010's rules** ("Services run inside Environments"): the Service Session enters the `BY_DEFAULT`
  Job Environments and the `ON_REQUEST` ones it requests, and not an `ON_REQUEST` one only the Step requests;
  Environment `variables` reach the Service's actions with the Service's own `variables` taking precedence
  (`service-environments-follow-activation`). A Service supplies its own values to a parameterized Environment, so its
  Session and a Task Session see different configurations of one Environment
  (`service-supplies-environment-parameters`), and an Environment's `enableIf` is evaluated with the Service's values,
  so it may exclude the Service's Session and not the Task's (`service-environment-disabled-for-service`). A Service's
  disabled entry declines a `BY_DEFAULT` Job Environment and has no effect on an attached Environment from a document
  that does not list `ENV_PARAMS`, which its Session still enters
  (`service-disabled-entry-for-pre-extension-environment`).
- **`openjd_env` within a Service** (§9.7): variables set by `onEnter` reach `onRun` and `onExit`, override declarative
  `variables`, and never propagate to Tasks (`service-on-enter-openjd-env-reaches-on-run`); they reach every
  `onHealthCheck` invocation of a `COMMAND` check too (`service-on-enter-openjd-env-reaches-health-check`).
  `openjd_redacted_env` from `onEnter` sets the variable for `onRun` and `onExit` only when the document declares
  `REDACTED_ENV_VARS`, and its value is masked in the log either way
  (`service-on-enter-openjd-redacted-env-with-extension`, `service-on-enter-openjd-redacted-env-without-extension`).
  `onEnter` can read its own Service's endpoint (lifecycle constraint 1) and unset a declarative variable with
  `openjd_unset_env`; `openjd_env` from `onRun` and `onHealthCheck` is ignored; and an `onExit` that emits `openjd_fail`
  does not fail the scope (`service-action-messages`). That the message marks `onExit` failed has no output a runner
  must show, so it is not checked.
- **Session end** (constraints 6–7): a Service's Session is ended, and its `onExit` run, when the scope fails
  (`service-on-exit-runs-after-task-failure`, `service-max-restarts-exhausted-task-never-runs`); a failing `onExit` does
  not fail the scope (`service-on-exit-failure-does-not-fail-scope`); `onExit` is not run when no action of the Service
  ran, as when the `onEnter` of an Environment only the Service requests fails with no restarts left
  (`service-start-failure-no-restarts-on-exit-not-run`).
- **External Services** (§1.2.2): a services-plus-environment attachment publishes an endpoint to a Job Template that
  knows nothing of `SERVICE`; the attachment's parameters are Job Parameters; a services-only attachment whose Service
  nothing in the Job lists is accepted but the Service never starts (`service-external-client-environment`,
  `service-external-parameter-override`, `service-external-services-only-attachment`), and so is one listed only by an
  attached Service that nothing lists (`service-external-listed-only-by-unused-service-never-started`); the attachment's
  `extensions` gate the §2.2.4 host/port functions for its own `variables` while the Job Template declares none
  (`service-external-client-environment-uses-service-functions`). An attached Service's Session enters the Environments
  of its own document and of earlier attachments only, never a later attachment's or the Job Template's, while the Task
  Session enters all of them (`service-external-enters-only-earlier-documents-environments`). Each attached Service
  declines its own document's client Environment. An attached Service may supply values to its own document's
  Environment (`service-external-supplies-parameters-to-own-environment`), and request an earlier attachment's with
  `required: false` and values of its own (`service-external-requests-earlier-attachment-environment`), which has no
  effect where no earlier attachment defines it (`service-external-optional-request-without-attachment`). Through such a
  request it can reach an earlier attachment's Service: the requested Environment lists that Service and sets a variable
  from its endpoint, and the requesting Service's Session waits for it and reads the variable
  (`service-external-reaches-earlier-attachment-service-through-client-environment`). Such a request is checked when the
  Job is created, so a key the Environment does not declare rejects the Job
  (`service-external-request-undeclared-parameter`), and so does an enabled one without `required: false` when its
  `enableIf` is known only then (`service-external-enabled-request-without-required-false`), whether or not anything
  lists the Service (`service-external-unused-service-enabled-request-without-required-false`). An attached Service with
  an empty scope takes no part in job creation's §7.4.1 steps 5 to 8, which include the checks of the parameters its
  `environment:` entries supply, and of those it must supply, made only when the Job is created, so an undeclared key or
  a wrong-typed value in its entry for an earlier attachment's Environment is not reported
  (`service-external-unused-service-entry-values-unchecked`) until a Step lists the Service
  (`service-external-unused-service-entry-values-checked-when-listed`), and neither is a value for its own document's
  Environment that is known only at job creation
  (`service-external-unused-service-own-environment-entry-job-creation-value-unchecked`), nor an undeclared key in its
  entry for its own document's Environment whose *enableIf* is known only then
  (`service-external-unused-service-own-environment-entry-undeclared-key-unchecked`,
  `service-external-unused-service-own-environment-entry-undeclared-key-checked-when-listed`). A literal wrong-typed
  value there is found by template validation of its document and rejects the Job whatever its scope
  (`service-external-unused-service-own-environment-entry-literal-value-rejected`). Nor is a parameter without a default
  of an earlier attachment's `BY_DEFAULT` Environment that it does not supply (constraint 7) reported while nothing
  lists it (`service-external-unused-service-missing-parameter-unchecked`); it is once a Step does
  (`service-external-unused-service-missing-parameter-checked-when-listed`), and the same holds for its own document's
  Environment when the entry that requests it has an *enableIf* known only at job creation
  (`service-external-unused-service-own-environment-missing-parameter-unchecked`,
  `service-external-unused-service-own-environment-missing-parameter-checked-when-listed`). Nor are its own
  `hostRequirements` resolved while nothing lists it, so an `anyOf` that resolves to no values is not reported
  (`service-external-unused-service-own-host-requirements-unresolved`) until a Step lists the Service
  (`service-external-unused-service-own-host-requirements-resolved-when-listed`). Its other job-creation
  checks are made whatever its scope, so a `maxRestarts` that resolves to -1 rejects the Job
  (`service-external-unused-service-max-restarts-negative`), and an Environment's `enableIf` that only such a Service
  would have read is evaluated once for the Job and its error reported
  (`service-external-unused-service-enable-if-error-reported`). An attached Service may also decline an earlier
  attachment's `BY_DEFAULT` Environment, here one with a parameter it does not supply
  (`service-external-declines-earlier-attachment-environment`) and an RFC 0008 wrapper that cannot wrap it
  (`service-external-declines-earlier-attachment-wrapper`), but not an `ALWAYS` one
  (`service-external-declines-earlier-attachment-always-environment`). An Environment from a document that does not list
  `ENV_PARAMS` behaves as `ALWAYS`, and a disabled entry for it has no effect and is not an error, as for a Step: the
  Service's Session still enters it (`service-external-disabled-entry-for-pre-extension-environment`), and so enters a
  wrapper from such a document that cannot wrap it, which rejects the Job
  (`service-external-disabled-entry-for-pre-extension-wrapper`). Its disabled entry resolves to its own document's
  Environment first (`service-external-own-environment-hides-earlier-same-name`), and otherwise among earlier
  attachments' Environments, whatever their `activation`. A name that two or more earlier attachments share is not an
  error: the entry refers to each, declining each `BY_DEFAULT` one
  (`service-external-declines-ambiguous-earlier-environments`), having no effect on one from a document without
  `ENV_PARAMS` (`service-external-disabled-entry-for-ambiguous-pre-extension-environments`), and being an error for an
  `ALWAYS` one (`service-external-declines-ambiguous-earlier-always-environment`), as for a Step. A disabled entry for
  an `ON_REQUEST` Environment has no effect (`service-external-disabled-entry-for-earlier-on-request-environment`). One
  that names the Job Template's Environment, a later attachment's (even `ALWAYS`), or no Environment at all has no
  effect, whatever `required` says (`service-external-disabled-entry-matching-nothing-ignored`).
- **Service names are per document** (§1.2.2 item 3): an attached Service named like an inline Service, or like another
  attachment's Service when nothing requires the name, is accepted; each document's Environment lists its own, so both
  start, each resolving its own `Service.<name>.*` (`service-external-same-name-as-inline-service`,
  `service-external-same-name-in-two-attachments`); with the RFC's Valkey Job Template and queue-cache attachment both
  declaring `Cache`, the Task's `Service.Cache.*` reaches the Job Template's Cache while the attached client
  Environment's `VALKEY_HOST` / `VALKEY_PORT` reach the queue's, on different ports, and neither answer leaks to the
  other consumer (`service-external-same-name-both-consumed`).
- **`externalServices`** (§1.1 item 9, §1.2.2 item 2, §9.8): a requirement satisfied by one attachment makes
  `Service.Ext.main.port` and `.connectAddress` resolve in the Task of a Step that lists `service: Ext`, and in a Job
  Environment of the Job Template that lists `service: Ext`, to the attached Service's endpoint
  (`service-required-satisfied-by-attachment`, `service-required-in-job-environment`); a Job whose requirement has no
  provider, two providers, a provider lacking the port, or a provider with the other protocol is rejected at submission
  (`service-required-no-provider`, `service-required-two-providers`, `service-required-provider-missing-port`,
  `service-required-protocol-mismatch`).
- **Failure and restart**: on an instance failure, `RERUN` cancels the running Task without counting a failure,
  relaunches `onRun`, and reruns completed Tasks against the new instance; `KEEP` lets the running Task finish and keeps
  completed results, gating only not-yet-started Tasks on the new instance (`service-rerun-relaunch`,
  `service-keep-relaunch`). Under `RERUN`, a Step outside the scope that depends on a returned Step runs its completed
  Tasks again too (`service-rerun-reruns-dependent-step`), and a Service that lists a returned Step is stopped and
  launched again only after that Step's second run, keeping its scope's completed Tasks under `KEEP`
  (`service-rerun-restarts-service-listing-returned-step`). A Service that was stopped because its scope completed, and
  whose scope includes a Step the `RERUN` returns, is started again in a new Service Session when that Step runs again
  (`service-rerun-restarts-stopped-service-of-returned-step`). Exhausting `maxRestarts` makes the Service FAILED and
  fails its scope, whether before any Task runs (`service-max-restarts-exhausted*`) or after some Tasks have completed,
  in which case the remaining Tasks never start and `onExit` runs (`service-keep-max-restarts-exhausted-mid-scope`). A
  ready timeout is an instance failure: the in-flight `onHealthCheck` is canceled, no Task runs, and `onExit` runs
  (`service-readiness-timeout-fails-scope`). A probe in flight when `onRun` exits is canceled, and no probe result after
  the exit makes the instance READY (`service-probe-after-on-run-exit-does-not-make-ready`; constraint 10). An
  `openjd_fail` message from `onRun` is an instance failure in itself: the scheduler cancels `onRun` — the instance
  never gets to print past it — and relaunches with the message as the reason
  (`service-on-run-openjd-fail-cancels-and-relaunches`); from `onEnter` the message fails the action whatever its exit
  status, a start failure that with `maxRestarts` 0 fails the scope while `onExit` still runs
  (`service-on-enter-openjd-fail-exit-zero-is-start-failure`), and so does an `onEnter` that exceeds its `timeout`
  (`service-on-enter-timeout-is-start-failure`; §9.7 item 1). A start failure — the `onEnter` of an Environment only the
  Service requests exiting non-zero — consumes a restart and the relaunch begins a new Service Session with a new
  working directory, re-entering the Environments and re-running `onEnter`
  (`service-start-failure-relaunches-in-new-session`). When an upstream Service begins a new Service Session, every
  Service that lists it, as in this fixture, is stopped and started again in a new Service Session once the upstream is
  READY; whether a relaunch after an instance failure reuses the Session is the scheduler's choice, so the fixture
  asserts that the dependent's `onEnter` ran as many times as the upstream's and that the Task served after the relaunch
  reached the upstream's new instance through the dependent
  (`service-dependent-restarts-when-upstream-gets-new-session`). A dependent that gives no `completedTasks` is handled
  as `RERUN` then, so the Tasks of its scope run again each time it is restarted
  (`service-dependent-without-completed-tasks-reruns-its-scope`). A Service that lists a Step that has failed is never
  started, and a Step that depends on that Step through the Service, or through an Environment that lists it, never runs
  (lifecycle constraints 2 and 6; `service-listing-a-failed-step-is-never-started`). A runner that stops the Job at its
  first failed Task passes it without applying either rule; the fixture binds one that keeps scheduling. A Task Session
  that entered a client Environment of a Service that then begins a new Service Session runs no further Tasks, so every
  later Task reads the new endpoint from the Environment's `variables`, in a new Session
  (`service-new-session-ends-client-sessions`). A new Service Session is required only after a start failure or host
  loss (step 3), and a start failure cannot be made to happen after the Service has served a Task, so a runner that
  relaunches every instance in place passes these fixtures without restarting a dependent or ending a client Session;
  each fixture's header says so.
- **Health after READY** (§9.4, *How Jobs Are Run* Service failure and restart): the probe that proved readiness keeps
  running every `healthIntervalSeconds`, and `failureThreshold` consecutive failures make the instance UNHEALTHY, an
  instance failure that takes the ordinary restart decision. A `COMMAND` probe that starts exiting non-zero after Task 1
  gets instance 1 canceled and, under `maxRestarts: 1` and `KEEP`, a second instance that serves the remaining Tasks
  (`service-health-command-fails-after-ready-relaunches`); a probe that fails twice and recovers under
  `failureThreshold: 3` changes nothing (`service-health-threshold-tolerates-blips`); a `TCP_CONNECT` probe refused by a
  process that closed its listener but is still running makes the instance UNHEALTHY, and with no restarts left the Job
  fails and `onExit` runs (`service-health-tcp-port-closed-while-process-hangs`); a `STDOUT` check with
  `healthIntervalSeconds` treats `openjd_service_ready` as a heartbeat and fails the instance when it stops
  (`service-health-stdout-heartbeat-missed`), while one without expects no heartbeat and a single ready line serves the
  whole Job (`service-health-stdout-no-heartbeat-configured`). Invocations of `onHealthCheck` never overlap one another
  and never run while `onEnter` or `onExit` runs (§9.7.1 rule 4): each action of the fixture holds an exclusive lock on
  one file while it runs, an invocation canceled at the Service's stop holds it for 1 s after the notice, and none finds
  it taken (`service-health-check-invocations-never-overlap`).
- **Wrap hooks** (§4.3 `WRAP_ACTIONS` constraint 6, §4.3.1): the four `onWrapService*` hooks of a wrapping Environment
  the Service requests run in place of the Service's actions with `WrappedAction.*` and the parallel `WrappedService.*`
  lists; the wrapped `onRun`'s `openjd_service_ready` and the health check's exit status are recognized through the wrap
  script; `onWrapEnvEnter`/`onWrapEnvExit` wrap the inner Environments the Service Session enters; the wrapper is not
  entered for the Task (`service-wrap-service-scoped-hooks`,
  `service-wrap-env-hooks-wrap-inner-environment-in-service-session`, `service-wrap-service-hooks-python`). A failed
  hook has the effect the failure of the action it wraps would have: an `onWrapServiceEnter` that exits 1 is a start
  failure (`service-wrap-service-enter-hook-failure-is-start-failure`), and an `onWrapServiceHealthCheck` that exits 1
  is a failed probe, so the instance never becomes READY
  (`service-wrap-service-health-check-hook-failure-is-failed-probe`). An `ON_REQUEST` wrapper that only Steps request
  coexists with a Service (`service-wrapper-on-request-for-steps-with-service`).
- **Submission-time checks** (§1.2.2 item 4): a wrapping Environment that a Service Session enters but that lacks the
  `onWrapService*` hooks is rejected — from a document without `SERVICE` attached to a Job declaring a Service, from a
  document that declares `SERVICE` but defines three hooks, or from a document without `ENV_PARAMS` that an attached
  Service's disabled entry cannot decline (`service-wrapper-without-service-declaration`,
  `service-wrapper-three-hooks-entered-by-service`, `service-external-disabled-entry-for-pre-extension-wrapper`). A
  Service whose own host requirements conflict with those of an Environment its Session enters is rejected
  (`service-combined-host-requirements-conflict`), and so is one that requires non-preemptible capacity and enters an
  Environment that requires preemptible capacity (`service-combined-preemptible-conflict`). A Service's enabled
  `environment:` entry that supplies a parameter to an attached Environment that declares none, here one from a document
  that does not list `ENV_PARAMS`, is rejected even with `required: false`, as a Step's is (Template Schemas §3.2
  constraint 5; `service-entry-supplies-parameters-to-environment-without-definitions`).
- **Not tested**: a single-host runner such as `openjd run` cannot show suspension (lifecycle constraint 9), relocation
  and host loss (Service failure and restart steps 5 and 6), the placement of a Service Session on a host that meets
  its combined host requirements and the allocation of their amounts (§9 item 5), so no execution fixture covers them.
  Nor does one cover a fixed `port` that the chosen host cannot provide (§9.3 item 2), which a fixture cannot arrange
  portably.

## Running the tests

`SERVICE` is an unreleased extension, so the runner's default pattern skips this folder (see [Unreleased
Extensions](../../README.md#unreleased-extensions)). Name the folder to run it. From the repo root:

```bash
# Run just the SERVICE extension tests
uv run conformance-tests/run_openjd_cli_tests.py 2023-09/SERVICE

# Run only the job execution tests
uv run conformance-tests/run_openjd_cli_tests.py 2023-09/SERVICE/jobs

# Pattern-match scenarios
uv run conformance-tests/run_openjd_cli_tests.py '2023-09/SERVICE/jobs/*relaunch*'

# Run every 2023-09 test, including SERVICE
uv run conformance-tests/run_openjd_cli_tests.py --include-unreleased '2023-09/*'
```

## Writing your own runner

See the top-level [conformance README](../../README.md) for the standard runner contract. The behavior specific to
`SERVICE`:

1. When a template declares `extensions: [SERVICE, ENV_PARAMS, EXPR]`, the runner must accept `services`,
   `externalServices`, `dependencies` on a Job Environment (`service` entries only), the `service: <name>` entry in
   every `dependencies` list, and `environment:` entries on Steps and Services, each entry giving exactly one of
   `dependsOn`, `step`, `service`, and `environment`; compute each Service's scope from those lists (§9.1: the Steps
   that list it, directly or through other Services, plus every Step whose Sessions enter a Job Environment that lists
   it); reject an unused Service or `externalServices` entry, a `Service.*` reference from a Step, Service, or Job
   Environment that does not list the dependency, a `dependencies` list on a Step Environment, a `dependencies` entry on
   an Environment naming a Step or an Environment, and a cycle in the combined Step/Service graph, in which a Job
   Environment that lists a Service adds an edge to it from every Step and Service whose Sessions enter it, with no
   exception for the listed Service's own Sessions; and validate every `<Service>` and `<ServiceRequirement>` per
   Template Schemas §9.9. Without `SERVICE` it must reject those fields, the `service` key included; with `SERVICE` but
   without `ENV_PARAMS` or `EXPR` it must reject the template. `runScope`, `jobServices`, and `stepServices` are unknown
   properties.
2. `openjd run` with `--env` must add an Environment Template's `services` to the Job as external Services, scoped by
   the same rules as inline ones over the combined Job and never started when nothing lists them, match each
   `externalServices` entry to exactly one attached Service of that name declaring the listed ports with the same
   protocols (§1.2.2 item 2, rejecting the run otherwise), apply the submission-time wrapper check of §1.2.2 item 4,
   treat the attachment's `parameterDefinitions` as Job Parameters, and keep a Service of one document distinct from a
   same-named Service of another (§1.2.2 item 3): a Job Template's `Service.*` references resolve to its own `services`
   and `externalServices`, and an Environment Template's within that document. It must resolve an attached Service's
   `environment:` entries among the Environments of its own document and of earlier attachments (§1.2 item 6 constraint
   5), the document's own first, and apply them by RFC 0010's rules for a Step's entries (Template Schemas §3.2 and
   §3.2.1). An enabled entry that does not name the document's own Environment must give `required: false`.
3. Before any Task of a Step runs, every Service whose scope includes the Step must be started in a Service Session of
   its own — after the Steps in its `dependencies` have completed and the Services in it are READY, entering the Job
   Environments its Sessions enter (chosen by RFC 0010's rules as for a Step, among those of its own document and of
   earlier attachments), with its own effective values, allocating its ports in each port's own `protocol` space,
   running `onEnter`, launching `onRun`, and probing it with its health check every `readinessIntervalSeconds` — and be
   READY. `Service.<name>.<port>.port` and `.connectAddress` must resolve in the Task's actions to an endpoint that
   reaches the process.
4. Once READY, and until the scope completes or an end of its current Service Session is decided, the runner must keep
   probing every `healthIntervalSeconds` (`TCP_CONNECT` and `COMMAND`; `STDOUT` only when the field is given, as a
   heartbeat deadline for `openjd_service_ready`), count consecutive failures, reset the count on a success, and on
   `failureThreshold` failures mark the instance UNHEALTHY, cancel `onRun` by its cancelation method, wait for it to
   exit, and take the restart decision below.
5. While the scope has work and no end of its current Service Session has been decided, an `onRun` exit, an
   `openjd_fail` from `onRun`, a ready timeout, a timed-out `onRun`, or an UNHEALTHY instance is an instance failure
   governed by `restartPolicy`: relaunch up to `maxRestarts` times, applying `completedTasks`; otherwise fail the scope.
   A failure before `onRun` is launched (an Environment's or the Service's `onEnter` exiting non-zero) is a start
   failure that consumes a restart and must be relaunched in a new Service Session. In every case the Service Session
   must be ended (`onRun` and any in-flight `onHealthCheck` canceled, `onExit` run if any action of the Service ran,
   Environments exited) when the scope completes or fails — that is, when no Step in the Service's scope has a Task left
   to run — each Service stopped before the Services it depends on, except one whose current instance has failed.
6. Under `WRAP_ACTIONS`, a wrapping Environment that a Service Session enters must run its `onWrapService*` hooks in
   place of the Service's actions with `WrappedAction.*` and `WrappedService.*` populated, scanning the wrap script's
   stdout for `openjd_*` messages.

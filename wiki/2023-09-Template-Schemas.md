# Template Schemas [Version: 2023-09]

This document contains the formal specifications for the Open Job Description Template schemas. There are two schemas
defined in this document:

1. The Job Template describes the shape of a Job, its runtime environment, and all the processes that will run as part
of it. Jobs are created from Job Templates by providing a value for each of the Job Parameters defined in the Template,
and instantiating the template with those values.
2. The Environment Template describes an Environment that is defined outside a Job. This can be used in render management
systems to allow users to define Environments that are automatically applied to Job Templates that are submitted for rendering.
With the `SERVICE` extension, an Environment Template may also, or instead, describe Services that are applied in the
same way.

Reading the broad overviews in [How Jobs Are Constructed](How-Jobs-Are-Constructed) and [How Jobs Are Run](How-Jobs-Are-Run)
might provide an easier introduction and broader context prior to reading the schema in entirety.

Both Templates are expressed as UTF-8 documents in either
[ECMA-404 JavaScript Object Notation (JSON)](https://www.json.org/json-en.html) or
[YAML Ain't Markup Language (YAML) 1.2](https://yaml.org/) interchange format.

Throughout this document, a "character" is a single Unicode code point; all length limits expressed in characters
(e.g. "Maximum length: 128 characters") are counts of Unicode code points, not bytes.

Notations used in this document to annotate aspects of the schema definition:

* `@fmtstring` - The value of the annotated property is a Format String. See [Format Strings](#73-format-strings).
  * `@fmtstring[host]` - The value is evaluated at runtime on the worker host on which the job is running. The value is otherwise
     evaluated when the job template is submitted and the render manager is constructing a job.
* `@expr <type>` - The value of the annotated property is an expression field with target type `<type>`. See
  [Expression Fields](#76-expression-fields).
* `@optional` - The annotated property is optional.
* `@extension EXTENSION_NAME` - The annotated property is available only when extension EXTENSION_NAME is requested
  in the `extensions` list of the template. Implementations can choose which extensions to support.
* `@incompatible PROPERTY_NAME` - The annotated property cannot be used in
combination with PROPERTY_NAME.

## 1. Root elements

### 1.1. Job Template

```yaml
specificationVersion: "jobtemplate-2023-09"
$schema: <string> # @optional
extensions: [ <ExtensionName>, ... ] # @optional
name: <JobName> # @fmtstring
description: <Description> # @optional
parameterDefinitions:  [ <JobParameterDefinition>, ... ] # @optional
jobEnvironments: [ <Environment>, ... ] # @optional
services: [ <Service>, ... ] # @optional @extension SERVICE
externalServices: [ <ServiceRequirement>, ... ] # @optional @extension SERVICE
steps: [<StepTemplate>, ...]
```

Where:

1. *specificationVersion* — A literal that identifies the document as adhering to this schema.
2. *$schema* — Ignored. This property is allowed for compatibility with JSON-editing IDEs.
3. *extensions* — If provided, is a non-empty list of extensions to the schema. Introduced in [RFC 0002](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0002-model-extensions.md).
      * Extensions available for specification version 2023-09: [TASK_CHUNKING](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0001-task-chunking.md),
         [REDACTED_ENV_VARS](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0003-redacted-env-vars.md),
         [FEATURE_BUNDLE_1](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0004-enhanced-limits-and-capabilities.md),
         [EXPR](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0005-expression-language.md),
         [WRAP_ACTIONS](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0008-environment-wrap-actions.md),
         [ENV_PARAMS](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0010-environment-parameters.md),
         [SERVICE](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0009-service.md)
      * A document that lists `ENV_PARAMS` without `EXPR` must be rejected.
4. *name* — The name to give to a Job that is created from the template. See: [&lt;JobName&gt;](#111-jobname).
5. *description* — A description to apply to all Jobs that are created from the template. It has no functional purpose,
   but may appear in UI elements. See: [&lt;Description&gt;](#72-description).
6. *parameterDefinitions* — A list of the Job Parameters that are available within the Job Template. Values
   for Job Parameters are defined when submitting the Job Template to create a Job to a render management system.
   The values of Job Parameters can be referenced in Format Strings.
   See: [&lt;JobParameterDefinition&gt;](#2-jobparameterdefinition).
      * Minimum number of elements: If provided, then this list must contain at least one element.
      * Maximum number of elements: The list must not contain more than 50
      elements or 200 elements with the `FEATURE_BUNDLE_1` extension.
7. *jobEnvironments* — An ordered list of the environments that are required to run Tasks in the Jobs created by this
   Job Template. These are entered in the order provided at the start of every Session for Tasks in the Job, and, with
   the `SERVICE` extension, of every Service Session that enters them, and exited in the reverse order at the end of
   those Sessions. The Environments that a render management system attaches to the Job from Environment Templates
   come before these, in the order they are attached. A Session enters them in that order, before the Environments of
   this list, and exits them after. Together they are the Job's Environment order. With the `ENV_PARAMS` extension, an
   Environment's *activation*, *enableIf*, and *exclusiveGroup*, and a Step's or, with the `SERVICE` extension, a
   Service's *environment* entries, decide which of these Sessions enter it.
   See: [&lt;Environment&gt;](#4-environment). Constraints:
      1. No two Environments in this list may have the same value for the `name` property.
      2. The Environments defined in this list must not have the same `name` as an Environment
         defined in any Step within the same Job Template.
8. *services* — The Services that the Jobs created from this Job Template run, each started before any Task in its scope
   is scheduled and stopped once its scope has no Task left to run (see
   [How Jobs Are Run](How-Jobs-Are-Run#service-lifecycle)). A Service's scope follows from the template's `dependencies`
   lists (see [Service scope](#91-service-scope)); the order of this list carries no meaning. Available only when using
   the `SERVICE` extension. See: [&lt;Service&gt;](#9-service-extension-service). Constraints:
      1. Minimum number of elements: If provided, then this list must contain at least one element.
      2. Maximum number of elements: The list must not contain more than 10 elements.
      3. No two Services in this list may have the same value for the `name` property.
      4. The `dependencies` of the Job Template's Steps, Services, and Job Environments form one graph, which must be
         acyclic (see [&lt;StepDependency&gt;](#32-stepdependency) constraint 12).
      5. See *externalServices* constraint 4.
      6. Every Service in this list has a non-empty scope (see [Service scope](#91-service-scope)).
9. *externalServices* — The external Services (see
   [Services from Environment Templates](#122-services-from-environment-templates)) whose endpoints this Job Template
   reads directly, each with the ports it uses; the scheduler matches each at submission to exactly one Service of that
   name among the attached Environment Templates' `services`. Available only when using the `SERVICE` extension. See:
   [&lt;ServiceRequirement&gt;](#98-servicerequirement). Constraints:
      1. Minimum number of elements: If provided, then this list must contain at least one element.
      2. Maximum number of elements: The list must not contain more than 10 elements.
      3. No two requirements in this list may have the same value for the `name` property.
      4. No requirement in this list may have the same `name` as a Service in *services*: a Service is either declared
         or required.
      5. Permitted only in a Job Template.
10. *steps* — A list of the Steps in the Job. See: [&lt;StepTemplate&gt;](#3-steptemplate).

#### 1.1.1. `<JobName>`

A [Format String](#73-format-strings) subject to the following constraints:

1. Allowed characters: Any unicode character except those in the Cc unicode character category.
2. Minimum length: 1 character.
3. Maximum length: 128 characters, after the format string has been resolved.
512 characters, after the format string has been resolved if using the
`FEATURE_BUNDLE_1` extension.

#### 1.1.2. `<ExtensionName>`

A literal string matching the following character regex: `[A-Z_0-9]{3,128}`.

### 1.2. Environment Template

```yaml
specificationVersion: environment-2023-09
$schema: <string> # @optional
extensions: [ <ExtensionName>, ... ] # @optional
parameterDefinitions: [ <JobParameterDefinition>, ... ] # @optional
environment: <Environment> # @optional
services: [ <Service>, ... ] # @optional @extension SERVICE
```

1. *specificationVersion* — A literal that identifies the document as adhering to this schema.
2. *$schema* — Ignored. This property is allowed for compatibility with JSON-editing IDEs.
3. *extensions* — If provided, is a non-empty list of extensions that this document uses, with the same available
   names and prerequisites as the Job Template. An extension listed here applies to the content of this document only.
   A Job Template does not need to list the extensions used by the Environment Templates a scheduler applies to it, and
   vice versa.
4. *parameterDefinitions* — A list of the Job Parameters that are available within the Environment Template. Values
   for Job Parameters are defined when submitting a Job Template to create a Job to a render management system.
   Both the Job Template and Environment Template(s) for a submission are allowed to contain definitions for the same
   job parameter name, but the submission must be rejected if any of the definitions of the same job parameter name
   have unresolvable conflicts
   (See: [Merging Environment Template Parameter Definitions](#121-merging-environment-template-parameter-definitions)).
   The values of Job Parameters can be referenced in Format Strings.
   See: [&lt;JobParameterDefinition&gt;](#2-jobparameterdefinition).
      * Minimum number of elements: If provided, then this list must contain at least one element.
      * Maximum number of elements: The list must not contain more than 50 elements.
5. *environment* — The definition of the Environment that the Environment Template defines.
   See [&lt;Environment&gt;](#4-environment). When *services* is also provided, the Environment may list those Services
   in its `dependencies`, which makes their endpoints visible to it.
6. *services* — The Services that the Environment Template defines. Available only when using the `SERVICE`
   extension. See [&lt;Service&gt;](#9-service-extension-service) and
   [Services from Environment Templates](#122-services-from-environment-templates). Constraints:
      1. Minimum number of elements: If provided, then this list must contain at least one element.
      2. Maximum number of elements: The list must not contain more than 10 elements.
      3. No two Services in this list may have the same value for the `name` property.
      4. The `dependencies` of the Services in this list form one graph, which must be acyclic. The graph also has an
         edge from each of these Services whose Sessions enter the document's *environment* to each Service that
         Environment lists (see [&lt;StepDependency&gt;](#32-stepdependency) constraint 12).
      5. Every entry of a Service's `dependencies` in this list uses the `service` key and names a Service in this list,
         or is an *environment* entry. It names no Step, since the document is written without knowing the Steps of the
         Job Templates it is applied to. An *environment* entry follows the rules for a Step's entry, as the paragraph
         before [&lt;StepDependency&gt;](#32-stepdependency) constraint 10 says, with this document in place of the Job
         Template, its *environment* in place of a *jobEnvironments* entry, and the Environment Templates attached
         before it in place of the attached ones ([§3.2.1](#321-resolving-external-environments)). This holds wherever
         those rules name a Job Template or a *jobEnvironments* entry, including how a name resolves, constraint 8, when
         an entry is checked, and the definition of an Environment without `ENV_PARAMS` active
         ([&lt;Environment&gt;](#4-environment) *activation*), in which this document, which lists `ENV_PARAMS`, stands
         in for the Job Template. A later attachment's Environments and the Job Template's are not among those the entry
         can name, so one that names only one of those resolves to no Environment. In addition, an enabled entry that
         does not name the document's own *environment* must give `required: false`. This is checked at template
         validation where the entry's *enableIf* is known there ([§7.6](#76-expression-fields) rule 5), and otherwise
         when the Job is created.

Subject to the constraint that at least one of *environment* or *services* must be provided.

#### 1.2.1. Merging Environment Template Parameter Definitions

When submitting a job using a Job Template and one or more Environment Templates, then two or more of the given Templates
may contain job parameter definitions with the same job parameter name. This section describes how we determine whether
those definitions are in conflict, and how the constraints that they define are merged to derive the constraints on the
job parameters' values.

Job Parameter Definitions for the same parameter name are in conflict if:

1. They have differing values for the `type` property of the job parameter definition; or
2. The parameter type is "PATH" and either the `objectType` or `dataFlow` properties are defined with different values.

Properties in a Job Parameter Definition such as the `minLength` and `allowedValues` define constraints on
the value for the job parameter. These constraints do not need to be identical in every Job Parameter Definition for the same
parameter name, but each constraint must become more constrained as a subsequent definition is merged with the previous
ones in processing order -- the Environment Templates are processed in an order defined by the render management system
or submission, and the Job Template is always processed last. The exception to this rule is the `default` property of a
Job Parameter Definition; the default value for a job parameter is always the last `default` value defined in the template
processing order. The merged job parameter definition that results from this process must be internally consistent to be considered
valid -- for example, the value of the `default` property must adhere to the constraints in the definition.
For a `RANGE_EXPR` parameter, each definition's *minLength* and *maxLength* keep the rule of the document that
contains it (see [§2.10](#210-jobrangeexprparameterdefinition-extension-expr)).

This merge applies to the top-level `parameterDefinitions` of each template only. The `envParameterDefinitions` of an
[&lt;Environment&gt;](#4-environment) (`@extension ENV_PARAMS`) are never merged. Each Environment's parameters are a
namespace of their own, even when two Environments, or an Environment and a Job Parameter, use the same name. An
Environment parameter's `default` that references `Param.<name>` or `RawParam.<name>` reads the merged Job Parameter's
value. So a Job Template that redefines a Job Parameter's `default` changes the default of every Environment parameter
that refers to it.

#### 1.2.2. Services from Environment Templates

Available when using the `SERVICE` extension.

An Environment Template that defines *services* defines Services that the scheduler applies to every Job Template
submitted through it, just as its *environment* defines an Environment applied to every submission. From the Job
Template's point of view these are **external Services**. Each Job that uses an external Service gets its own instance
of it. An external Service's scope is computed over the combined Job by the same rules as an inline Service's (see
[Service scope](#91-service-scope)): typically the Environment defined alongside it lists it, which puts in its scope
every Step whose Sessions enter that Environment, and the Service declines that Environment for its own Sessions; or a
Step, Service, or Job Environment of the Job Template lists it in its `dependencies`, through an `externalServices`
requirement. Either way it runs only when some Step falls in its scope. An attached Service that nothing in the combined
Job lists has an empty scope and is never started; this is not an error. An attached Service with an empty scope takes
no part in steps 5 to 8 of [§7.4.1](#741-job-creation-with-env_params): no effective values are computed for it, no
Environment's *enableIf* is evaluated for it, no *hostRequirements* are resolved for it, neither its own nor an
Environment's, no combined host requirements are formed for it, and no check over its set of Environments is made. So
the checks of the parameters its `environment:` entries supply and of the parameters it must supply, wherever they are
made only then, are not made, whichever document's Environment an entry names ([§3.2](#32-stepdependency) constraints 5,
6 and 7, [§3.2.1](#321-resolving-external-environments) item 1, and resolving a value given as a format string), and an
Environment's *enableIf* or *hostRequirements* that only such a Service would have read is evaluated or resolved once
for the Job, as for one that is evaluated or resolved for no Step (§7.4.1 steps 6 and 8). Whether an attached Service's
scope is empty depends on which Environments the Sessions of the Steps, and of the Services that depend on it, enter
([Service scope](#91-service-scope) rules 2 and 3). So it is decided from the results of §7.4.1 steps 4 to 6, first for
the Steps and then for the Services as their scopes become known: a Service's scope is known not to be empty once a Step
is known to be in it, from those results or from steps 5 and 6 already taken for a Service that depends on it, and its
own steps 5 and 6 are then taken; for such a Service, step 5's "before any *enableIf* of step 6 is evaluated" means
before its own step 6. An attached Service whose scope no such result shows to be non-empty has an empty scope and no
Sessions, so no edge from its Sessions is part of the graph of [§3.2](#32-stepdependency) constraint 12. Steps 5 to 8
are taken for an attached Service only once its scope is known, and the evaluations and resolutions once for the Job of
steps 6 and 8 come after every Service's. The errors that §7.4.1 steps 2 to 4 find in its entries, and other checks made
when the Job is created, such as that a *maxRestarts* given as a format string resolves to 0 or greater
([§9.5.1](#951-numeric-fmtstring-fields)), are made whatever its scope, unless the rule itself is limited to Services
with a non-empty scope, as item 4 below is. So an ambiguous name in an enabled entry (§3.2.1 item 3), or an enabled
entry that does not name the document's own *environment* and does not give `required: false`
([§1.2](#12-environment-template) item 6 constraint 5), is reported whatever its scope. An error that template
validation of its document finds, such as a literal value in an entry for that document's *environment* that the
parameter's type does not accept, is reported whatever its scope.

A `Service.*` reference resolves within its own document: in an Environment Template to the document's *services*, in a
Job Template to its *services* or *externalServices* (see [Value References](#731-value-references)). No reference
crosses a document boundary except through a requirement, so every `Service.*` reference in every template can be
validated without knowledge of the scheduler's configuration. A Job Template that reads an external Service's endpoint
declares a requirement for it in `externalServices` (see [&lt;ServiceRequirement&gt;](#98-servicerequirement)).

When a submission combines a Job Template with one or more Environment Templates:

1. Every attached Service is part of the combined Job, and the attached Environments come first in the Job's Environment
   order, before the Job Template's own (see [Job Template](#11-job-template) *jobEnvironments*). Wherever the `SERVICE`
   rules speak of a Job Environment, as [Service scope](#91-service-scope) and
   [&lt;StepDependency&gt;](#32-stepdependency) constraint 12 do, an attached Environment of the combined Job counts as
   one. The limit of 10 Services applies to each document's *services* list; the scheduler bounds the total through how
   many Environment Templates it attaches.
2. Each entry of `externalServices` must match exactly one Service with the same `name` among the attached Environment
   Templates' *services*, and that Service must declare every port the requirement lists, with the same `protocol`. If
   no attached Service has the name, if two or more do, if the matched Service lacks a listed port, or if a port's
   protocol differs, the submission must be rejected, naming the requirement and the cause. Matching uses the
   requirement alone; the scheduler reads nothing else from the Job Template.
3. Service names are per document. A Job Template's `Service.*` references resolve to its own `services` and
   `externalServices`, and an attached Service that happens to share a name with an inline Service is neither visible to
   the Job Template nor a conflict; it runs when some Step falls in its scope (see [Service scope](#91-service-scope)),
   for example through the Environment defined alongside it, and reaches the Job's Tasks through that Environment. Two
   attached Services with the same `name` are an error only when a requirement names it. A scheduler must keep
   same-named Services from different documents distinct (for example, by qualifying each with its document).
4. A wrapping Environment (one defining the `WRAP_ACTIONS` hooks) wraps every action that runs inside it (see
   [&lt;EnvironmentActions&gt;](#43-environmentactions) `WRAP_ACTIONS` constraint 6), so one that a Service Session
   enters must define the `onWrapService*` hooks. Whether a Service Session enters an attached Environment is known only
   for the combined Job, so if the Sessions of any Service with a non-empty scope enter a wrapping Environment of the
   combined Job, other than a Step Environment, that does not define all four `onWrapService*` hooks, the submission
   must be rejected, identifying the Environment, the document that defines it, and the Service. A document that does
   not declare `SERVICE` cannot define those hooks, so a wrapping Environment from such a document is rejected in any
   Job that has a Service whose Sessions enter it. The remedies are for that document to declare `SERVICE` and define
   the hooks, or to declare `ENV_PARAMS` and `EXPR` and make the wrapper `ON_REQUEST` or `BY_DEFAULT`. Whether a
   Service's Sessions then enter it follows from its *activation* ([&lt;Environment&gt;](#4-environment) *activation*)
   and the Service's *environment* entries ([&lt;StepDependency&gt;](#32-stepdependency) *enableIf*, with
   [§1.2](#12-environment-template) item 6 constraint 5 for an Environment Template's Service). A wrapping Environment
   in a Step's `stepEnvironments` is never entered by a Service Session and is not subject to this check.

Items 2 and 4, the `ENV_PARAMS` checks that need the attached Environments (made at the steps of
[§7.4.1](#741-job-creation-with-env_params) and applied to Services as to Steps), the cycles of
[&lt;StepDependency&gt;](#32-stepdependency) constraint 12 whose edges depend on the attached Environments,
[&lt;EnvironmentActions&gt;](#43-environmentactions) `WRAP_ACTIONS` constraint 6 for an attached wrapping Environment, a
Service's scope where it depends on the attached Environments, and resolving and checking an Environment Template
Service's *environment* entries against the Environment Templates attached before its own
([§1.2](#12-environment-template) item 6 constraint 5) are the only checks that require the combined Job; everything
else is checked when each document is validated on its own.

## 2. `<JobParameterDefinition>`

```bnf
<JobParameterDefinition> ::= <JobStringParameterDefinition> | <JobPathParameterDefinition> |
                             <JobIntParameterDefinition> | <JobFloatParameterDefinition> |
                             <JobBoolParameterDefinition> |              # @extension EXPR
                             <JobRangeExprParameterDefinition> |         # @extension EXPR
                             <JobListStringParameterDefinition> |        # @extension EXPR
                             <JobListPathParameterDefinition> |          # @extension EXPR
                             <JobListIntParameterDefinition> |           # @extension EXPR
                             <JobListFloatParameterDefinition> |         # @extension EXPR
                             <JobListBoolParameterDefinition> |          # @extension EXPR
                             <JobListListIntParameterDefinition>         # @extension EXPR
```

When the `EXPR` extension is enabled, job parameter and task parameter type names become
case-insensitive. For example, `INT`, `Int`, and `int` are all equivalent, as are
`LIST[STRING]`, `List[String]`, and `list[string]`. See
[RFC 0007](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0007-extend-parameter-types.md)
for the design rationale.

The `userInterface` property on parameter definitions provides hints to user interface implementations. Its fields are suggestions for how to present the parameter, not validation constraints. If a field does not apply to the chosen UI element, it should be ignored. Properties outside of `userInterface`, such as `allowedValues`, `minValue`, and `maxValue`, are constraints that must be enforced during validation.

### 2.1. `<JobStringParameterDefinition>`

Defines a job parameter that allows input of a single string value to a Job Template.

The value of a Job Parameter of this type referenced in format strings as both:

1. `Param.<name>` and
2. `RawParam.<name>`

A `<JobStringParameterDefinition>` is the object:

```yaml
name: <Identifier>
type: "STRING"
description: <Description> # @optional
default: <JobParameterStringValue> # @optional
allowedValues: [ <JobParameterStringValue>, ... ] # @optional
minLength: <integer>,# @optional
maxLength: <integer> # @optional
userInterface: # @optional
   control: enum("LINE_EDIT", "MULTILINE_EDIT", "DROPDOWN_LIST", "CHECK_BOX", "HIDDEN") # @optional
   label: <UserInterfaceLabelStringValue> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
```

Where:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *default* — Default value to use for the parameter if the submission does not include a value for it.
   See: [&lt;JobParameterStringValue&gt;](#25-jobparameterstringvalue).
4. *allowedValues* — An array of the values that the parameter is allowed to be. It is an error to provide a value that is
   not in this list, if the list is defined. See: [&lt;JobParameterStringValue&gt;](#25-jobparameterstringvalue).
5. *minLength* — The minimum allowable length of the parameter string value.
6. *maxLength* — The maximum allowable length of the parameter string value.
7. *userInterface* — User interface hints for this parameter. See [§2](#2-jobparameterdefinition) for how implementations should treat these fields.
    1. *control* — The user interface control to use when editing this parameter.
       The default, if not provided, is "LINE_EDIT" when *allowedValues* is not provided, "DROPDOWN_LIST" when it is.
        1. "LINE_EDIT" — This is a freeform string line edit control. Cannot be used when *allowedValues* is provided.
        2. "MULTILINE_EDIT" — This is a freeform string multi-line edit control. It uses a fixed width font, intended for
           editing script code. The vertical size of this control is set to grow to fit the available space. Cannot be
           used when *allowedValues* is provided.
        3. "DROPDOWN_LIST" — This is a dropdown list, for selecting from a fixed set of values. It requires that
           *allowedValues* is also provided.
        4. "CHECK_BOX" — This is a checkbox control. It requires that *allowedValues* is also provided, and contains two
           values, case-insensitive, one representing true and another representing false.
            * Valid pairs are ["true", "false"], ["yes", "no"], ["on", "off"], and ["1", "0"].
        5. "HIDDEN" — This hides the parameter from the user interface.
    2. *label* — The user interface label to use when displaying the parameter's edit control. If not provided, the
       implementation should default to using the parameter *name*.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — Parameters with the same *groupLabel* value should be placed together in a grouping control with the
       value of *groupLabel* as its label.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).

With the EXPR extension, the value of a Job Parameter of this type is referenced in format strings as `Param.<name>`, returning a `string` type value.

### 2.2. `<JobPathParameterDefinition>`

Defines a job parameter that allows input to a Job Template of a single string value that represents a file or directory
path on a filesystem, or a URI. This parameter type differs from a
[`<JobStringParameterDefinition>`](#21-jobstringparameterdefinition) in that the value of the parameter automatically has
defined and matching path mapping rules applied to it.

The value of a Job Parameter of this type referenced in format strings as both:

1. `Param.<name>` — the value of the parameter with applicable path mapping applied to it; and
2. `RawParam.<name>` — the value of the parameter after the join described under *default* below, with no path
   mapping applied to it.

**`@extension EXPR` — URI values**: When the EXPR extension is enabled, PATH parameter values
may be URIs (values with a `scheme://` prefix, e.g. `s3://bucket/key`). URI values are not
subject to relative path resolution — they are not joined with the job template directory or
the current working directory. If no path mapping rule matches a URI value, it passes through
to `Param.<name>` unchanged. See the
[Expression Language path type description](2026-02-Expression-Language#121-types) for how
path operations handle URIs.

A `<JobPathParameterDefinition>` is the object:

```yaml
name: <Identifier>
type: "PATH"
description: <Description> # @optional
default: <JobParameterStringValue> # @optional
allowedValues: [ <JobParameterStringValue>, ... ] # @optional
minLength: <integer> # @optional
maxLength: <integer> # @optional
objectType: enum("FILE", "DIRECTORY") # @optional
dataFlow: enum("NONE", "IN", "OUT", "INOUT") # @optional
userInterface: # @optional
   control: enum("CHOOSE_INPUT_FILE", "CHOOSE_OUTPUT_FILE", "CHOOSE_DIRECTORY", "DROPDOWN_LIST", "HIDDEN") # @optional
   label: <UserInterfaceLabelString> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
   fileFilters: [ <JobPathParameterFileFilter>, ... ] # @optional
   fileFilterDefault: <JobPathParameterFileFilter> # @optional
```

Where:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *default* — Default value to use for the parameter if the submission does not include a value for it.
   See: [&lt;JobParameterStringValue&gt;](#25-jobparameterstringvalue). When a Job is created from the template,
   a non-empty default that is not a URI is resolved as follows. Template validation does not apply these rules.
    1. The default must be a relative path. An absolute path is an error.
    2. The default is joined with the directory containing the Job Template, and the result is lexically
       normalized: `.` components are removed and `..` components are applied, without resolving symbolic links.
    3. The normalized result must be the Job Template's directory or a path within it. Otherwise it is an error;
       for example, `../x` and `a/../../x` are errors.

   In a document that lists the `ENV_PARAMS` extension, "Template validation does not apply these rules" does not hold:
   template validation applies these rules to a non-empty default that is not a URI, with both POSIX and Windows path
   rules, and the document is invalid if, for some directory the Job Template could be in, the default breaks them with
   either. So such a default works on every operating system and in every directory: `/tmp/output` is an error, because
   it is absolute with POSIX paths and, with Windows paths, rooted at the drive, outside a directory such as `C:\jobs`;
   and `../jobs/x` is an error, because it is outside a directory with another name, such as `/work`. This is a rule of
   template validation, not an early report of a Job creation error ([§7.6](#76-expression-fields) rule 6). It does not
   depend on any option an implementation offers to accept absolute or walk-up defaults at Job creation; such an option
   keeps its effect for a document that does not list `ENV_PARAMS`.

   A value supplied for the parameter when submitting a Job is not subject to these rules. It may be absolute or
   relative; a relative value is joined with the current working directory of the submission and lexically
   normalized in the same way. URI values are never joined; see *URI values* above.
4. *allowedValues* — An array of the values that the parameter is allowed to be. It is an error to provide a value that is
   not in this list, if the list is defined. See: [&lt;JobParameterStringValue&gt;](#25-jobparameterstringvalue).
   Template validation checks a *default* against this list as written. Job creation checks the value after the
   join described under *default* (with the Job Template's directory for a default, or with the current working
   directory for a submitted relative value), because the join is performed by the submitting client and the
   Job may be created elsewhere from the joined values. A relative *default* can therefore satisfy both checks
   only if the list contains both the default as written and its joined path. In practice, use *allowedValues*
   with absolute paths or URIs, not with a relative *default*.
5. *minLength* — The minimum allowable length of the parameter string value. Checked twice, as for *allowedValues*:
   at template validation against the *default* as written, and at job creation against the joined value.
6. *maxLength* — The maximum allowable length of the parameter string value. Checked twice, as for *allowedValues*:
   at template validation against the *default* as written, and at job creation against the joined value.
7. *objectType* — The type of object the path represents; either a FILE or a DIRECTORY. Default is DIRECTORY.
8. *dataFlow* — Whether the object the path represented serves as input, output or both for the Job. Default is NONE.
9. *userInterface — User interface properties for this parameter*
    1. *control* — The user interface control to use when editing this parameter. The default, if not provided, depends on
       *objectType*, *dataFlow*, and *allowedValues*. If *objectType* is FILE, then if *dataFlow* is "OUT", it is
       "CHOOSE_OUTPUT_FILE", otherwise it is "CHOOSE_INPUT_FILE". If *objectType* is not "FILE", then it is
       "CHOOSE_DIRECTORY". If *allowedValues* is provided, then the default is instead "DROPDOWN_LIST".
        1. "CHOOSE_INPUT_FILE" — This is a combination of a line edit and a button that uses the system's input file
           dialog. Cannot be used when *allowedValues* is provided.
        2. "CHOOSE_OUTPUT_FILE" — This is a combination of a line edit and a button that uses the system's output/save
           file dialog. Cannot be used when *allowedValues* is provided.
        3. "CHOOSE_DIRECTORY" — This is a combination of a line edit and a button that uses the system's directory dialog.
           Cannot be used when *allowedValues* is provided.
        4. "DROPDOWN_LIST" — This is a dropdown list, for selecting from a fixed set of values. It requires that
           *allowedValues* is also provided.
        5. "HIDDEN" — This hides the parameter from the user interface.
    2. *label* — The user interface label to use when displaying the parameter's edit control. If not provided, the
       implementation should default to using the parameter *name*.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — Parameters with the same *groupLabel* value should be placed together in a grouping control with the
       value of *groupLabel* as its label.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    4. fileFilters — Can be provided when the *uiControl* is "CHOOSE_INPUT_FILE" or "CHOOSE_OUTPUT_FILE". Defines the file
       filters that are shown in the file choice dialog. Maximum of 20 filters.
    5. fileFilterDefault — Can be provided when the *uiControl* is "CHOOSE_INPUT_FILE" or "CHOOSE_OUTPUT_FILE". The
       default file filter that's shown in the file choice dialog.

With the EXPR extension, the value of a Job Parameter of this type is referenced in format strings as `Param.<name>`, returning a `path` type value.

### 2.3 `<JobIntParameterDefinition>`

Defines a job parameter that allows input to a Job Template of a single integer value.

The value of a Job Parameter of this type referenced in format strings as both:

1. `Param.<name>` and
2. `RawParam.<name>`

A `<JobIntParameterDefinition>` is the object:

```yaml
name: <Identifier>
type: "INT"
description: <Description> # @optional
default: <integer> | <intstring> # @optional
allowedValues: [ <integer> | <intstring>,... ] # @optional
minValue: <integer> | <intstring> # @optional
maxValue: <integer> | <intstring> # @optional
userInterface:  # @optional
   control: enum("SPIN_BOX", "DROPDOWN_LIST", "HIDDEN") # @optional
   label: <UserInterfaceLabelStringValue> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
   singleStepDelta: <positiveint> # @optional

```

Where `<intstring>` is a string whose value is the string representation of an integer value in base-10, with optional
white space around it (see [Numeric strings](#75-numeric-strings)), and:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *default* — Default value to use for the parameter if the submission does not include a value for it.
4. *allowedValues* — An array of the values that the parameter is allowed to be. It is an error to provide a value that is
   not in this list, if the list is defined.
5. *minValue* — Minimum allowable value for the parameter. It is an error to provide a value for the parameter that is
   less than this.
6. *maxValue* — Maximum allowable value for the parameter. It is an error to provide a value for the parameter that is
   greater than this.
7. *userInterface — User interface properties for this parameter*
    1. *control* — The user interface control to use when editing this parameter. The default, if not provided, is
      "SPIN_BOX" when *allowedValues* is not provided, "DROPDOWN_LIST" when it is.
        1. "SPIN_BOX" — This is an integer editing control. Cannot be used when *allowedValues* is provided.
        2. "DROPDOWN_LIST" — This is a dropdown list, for selecting from a fixed set of values. It requires that
           *allowedValues* is provided.
        3. "HIDDEN" — This hides the parameter from the user interface.
    2. *label* — The user interface label to use when displaying the parameter's edit control. If not provided, the
       implementation should default to using the parameter *name*.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — Parameters with the same *groupLabel* value should be placed together in a grouping control with the
       value of *groupLabel* as its label.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    4. *singleStepDelta* — How much the value changes for a single step modification, such as selecting an up or down
       arrow in the user interface control.

With the EXPR extension, the value of a Job Parameter of this type is referenced in format strings as `Param.<name>`, returning an `int` type value.

### 2.4. `<JobFloatParameterDefinition>`

Defines a job parameter that allows input to a Job Template of a single floating point or integer value.

The value of a Job Parameter of this type referenced in format strings as both:

1. `Param.<name>` and
2. `RawParam.<name>`

A `<JobFloatParameterDefinition>` is the object:

```yaml
name: <Identifier>
type: "FLOAT"
description: <Description> # @optional
default: <float> | <floatstring> # @optional
allowedValues: [ <float> | <floatstring>,... ] # @optional
minValue: <float> | <floatstring> # @optional
maxValue: <float> | <floatstring> # @optional
userInterface: # @optional
   control: enum(SPIN_BOX, DROPDOWN_LIST, HIDDEN) # @optional
   label: <UserInterfaceLabelStringValue> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
   decimals: <integer> # @optional
   singleStepDelta: <positivefloat> # @optional
```

Where `<floatstring>` is a string whose value is the string representation of a floating point or integer value in
base-10, with optional white space around it (see [Numeric strings](#75-numeric-strings)), and:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *default* — Default value to use for the parameter if the submission does not include a value for it.
4. *allowedValues* — An array of the values that the parameter is allowed to be. It is an error to provide a value that is
   not in this list, if the list is defined.
5. *minValue* — Minimum allowable value for the parameter. It is an error to provide a value for the parameter that is
   less than this.
6. *maxValue* — Maximum allowable value for the parameter. It is an error to provide a value for the parameter that is
   greater than this.
7. *userInterface — User interface properties for this parameter*
    1. *control* — The user interface control to use when editing this parameter. The default, if not provided, is
       "SPIN_BOX" when *allowedValues* is not provided, "DROPDOWN_LIST" when it is.
        1. "SPIN_BOX" — This is a floating point editing control. Cannot be used when *allowedValues* is provided.
        2. "DROPDOWN_LIST" — This is a dropdown list, for selecting from a fixed set of values. It requires that
           *allowedValues* is provided.
        3. "HIDDEN" — This hides the parameter from the user interface.
    2. *label* — The user interface label to use when displaying the parameter's edit control. If not provided, the
       implementation should default to using the parameter *name*.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — Parameters with the same *groupLabel* value should be placed together in a grouping control with the
       value of *groupLabel* as its label.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    4. *decimals* — This is the number of places editable after the decimal point. If *decimals* is not provided then an
       adaptive decimal mode will be used.
    5. *singleStepDelta* — How much the value changes for a single step modification, such as selecting an up or down
       arrow in the user interface control. If *decimals* is provided, this is an absolute value, otherwise it is the
       fraction of the current value to use as an adaptive step.

In a format string, a value given as a `<float>` number is written as Python's `repr(float)` writes it, as the
[Expression Language](2026-02-Expression-Language#134-float-value-pass-through) writes a computed float, except that
zero is always `0.0`: `default: 2` is `2.0`, and `default: 1.0e+20` is `1e+20`.

With the EXPR extension, the value of a Job Parameter of this type is referenced in format strings as `Param.<name>`, returning a `float` type value.

### 2.5. `<JobParameterStringValue>`

*This is a supplemental value type referenced by the parameter definitions in sections 2.1–2.4 and 2.9+.*

A string value subject to the following constraints:

1. Allowable characters: Any.
2. Minimum length: There is no minimum length.
3. Maximum length: 1024 characters.

### 2.6. `<UserInterfaceLabelStringValue>`

*This is a supplemental value type referenced by the parameter definitions in sections 2.1–2.4 and 2.9+.*

A string value subject to the following constraints:

1. Allowable characters: Any unicode character except those in the Cc unicode character category.
2. Minimum length: 1 character.
3. Maximum length: 64 characters.

### 2.7. `<JobPathParameterFileFilter>`

*This is a supplemental value type referenced by the parameter definitions in sections 2.1–2.4 and 2.9+.*

Represents one named file type for an input or output file choice dialog. For example:
`{"label": "Image Files", "patterns": ["*.png", "*.jpg", "*.exr"]}` or `{"label": "All Files", "patterns": ["*"]}`.

A `<JobPathParameterFileFilter>` is the object:

```yaml
label: <UserInterfaceLabelStringValue>
patterns: [ <FileDialogFilterPatternStringValue>, ... ]
```

### 2.8. `<FileDialogFilterPatternStringValue>`

*This is a supplemental value type referenced by the parameter definitions in sections 2.1–2.4 and 2.9+.*

A string value subject to the following constraints:

1. Allowable values: "*", "*.*", and "*.[:file-extension-chars:]+". The characters that :file-extension-chars: can take on
   are any unicode character except
    1. The Cc unicode character category.
    2. Path separators "\" and "/".
    3. Wildcard characters "*", "?", "[", "]".
    4. Characters commonly disallowed in paths: "#", "%", "&", "{", "}", "<", ">", "$", "!", "'", "\"", ":", "@", "`", "|",
       and "=".
2. Minimum length: 1 character.
3. Maximum length: 20 characters.

### 2.9. `<JobBoolParameterDefinition>` `@extension EXPR`

Defines a job parameter that accepts a boolean value.

```yaml
name: <Identifier>
type: "BOOL"
description: <Description> # @optional
default: <bool> # @optional
userInterface: # @optional
   control: enum("CHECK_BOX", "HIDDEN") # @optional
   label: <UserInterfaceLabelStringValue> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
```

Accepted values are:
- JSON/YAML boolean literals: `true`, `false`
- Integer or float `1` or `1.0` (true), `0` or `0.0` (false)
- Case-insensitive strings representing true: `"true"`, `"yes"`, `"on"`, `"1"`
- Case-insensitive strings representing false: `"false"`, `"no"`, `"off"`, `"0"`

Where:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *default* — Default value to use for the parameter if the submission does not include a value for it.
4. *userInterface* — User interface properties for this parameter.
    1. *control* — The user interface control to use when editing this parameter. The default, if not provided, is "CHECK_BOX".
        1. "CHECK_BOX" — A checkbox control for boolean input.
        2. "HIDDEN" — This hides the parameter from the user interface.
    2. *label* — The user interface label to use when displaying the parameter's edit control. If not provided, the
       implementation should default to using the parameter *name*.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — Parameters with the same *groupLabel* value should be placed together in a grouping control with the
       value of *groupLabel* as its label.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).

The value of a Job Parameter of this type is referenced in format strings as `Param.<name>`, returning a `bool` type value.

Note: Unlike other parameter types, `BOOL` does not support `allowedValues` because restricting
to only `true` or only `false` does not provide meaningful value.

### 2.10. `<JobRangeExprParameterDefinition>` `@extension EXPR`

Defines a job parameter that accepts a range expression string conforming to the
[`<IntRangeExpr>`](#34111-intrangeexpr) grammar.

```yaml
name: <Identifier>
type: "RANGE_EXPR"
description: <Description> # @optional
default: <string> # @optional, must be valid <IntRangeExpr>
minLength: <integer> # @optional
maxLength: <integer> # @optional
userInterface: # @optional
   control: enum("LINE_EDIT", "HIDDEN") # @optional
   label: <UserInterfaceLabelStringValue> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
```

Where:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *default* — Default value to use for the parameter if the submission does not include a value for it.
   Must be a valid `<IntRangeExpr>`.
4. *minLength* — Minimum string length of the range expression. Must be >= 1 if provided.
5. *maxLength* — Maximum string length of the range expression. Default is 1024.
6. *userInterface* — User interface properties for this parameter.
    1. *control* — The user interface control to use when editing this parameter. The default, if not provided, is "LINE_EDIT".
        1. "LINE_EDIT" — A single-line text input for entering range expressions.
        2. "HIDDEN" — This hides the parameter from the user interface.
    2. *label* — The user interface label to use when displaying the parameter's edit control. If not provided, the
       implementation should default to using the parameter *name*.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — Parameters with the same *groupLabel* value should be placed together in a grouping control with the
       value of *groupLabel* as its label.
       See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).

In a document that lists the `ENV_PARAMS` extension, *minLength* and *maxLength* are checked against two strings, and
both must satisfy them. The strings are the value as written (the string submitted for the parameter, or the
`default`), and its [canonical form](#34111-intrangeexpr). So with `maxLength: 3`, the value `1,2,3` is rejected
although its canonical form `1-3` fits. With `minLength: 4`, the value `1-3:2` is rejected because its canonical form
`1,3` is too short. This rule applies only to a document that lists `ENV_PARAMS`, so templates that do not list it
keep their meaning. When a Job Parameter's definitions in several templates are merged
([§1.2.1](#121-merging-environment-template-parameter-definitions)), it applies to the *minLength* and *maxLength* of
each definition whose document lists `ENV_PARAMS`, and not to those of a definition in a Job Template or Environment
Template that does not list it. So adding `ENV_PARAMS` to a document changes how the *minLength* and
*maxLength* of that document's existing RANGE_EXPR Job Parameters are checked, and a value that the document accepted
before can be rejected after.

The value of a Job Parameter of this type is referenced in format strings as:

1. `Param.<name>` — Returns a `range_expr` type value.
2. `RawParam.<name>` — Returns a `range_expr` type value (identical to `Param.<name>`).
3. `list(Param.<name>)` — Returns a `list[int]` with the expanded values.

### 2.11. `<JobListStringParameterDefinition>` `@extension EXPR`

Defines a job parameter that accepts a list of string values.

```yaml
name: <Identifier>
type: "LIST[STRING]"
description: <Description> # @optional
default: [ <string>, ... ] # @optional
minLength: <integer> # @optional
maxLength: <integer> # @optional
item: # @optional
  allowedValues: [ <string>, ... ] # @optional
  minLength: <integer> # @optional
  maxLength: <integer> # @optional
userInterface: # @optional
   control: enum("LINE_EDIT_LIST", "HIDDEN") # @optional
   label: <UserInterfaceLabelStringValue> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
```

Where:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *default* — Default value to use for the parameter if the submission does not include a value for it.
4. *minLength*/*maxLength* — Constrain the number of items in the list.
5. *item* — Constraints for each item in the list.
    1. *allowedValues* — An array of the values that each item is allowed to be.
    2. *minLength*/*maxLength* — Constrain the string length of each item.
6. *userInterface* — User interface properties for this parameter.
    1. *control* — The user interface control to use when editing this parameter. The default, if not provided, is "LINE_EDIT_LIST".
        1. "LINE_EDIT_LIST" — A list of line edit controls.
        2. "HIDDEN" — This hides the parameter from the user interface.
    2. *label* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).

The value of a Job Parameter of this type is referenced in format strings as:

1. `Param.<name>` — Returns a `list[string]` type value.
2. `Param.<name>[i]` — Returns the i-th element as `string`.
3. `len(Param.<name>)` — Returns the count of elements.

### 2.12. `<JobListPathParameterDefinition>` `@extension EXPR`

Defines a job parameter that accepts a list of path values.

```yaml
name: <Identifier>
type: "LIST[PATH]"
description: <Description> # @optional
objectType: enum("FILE", "DIRECTORY") # @optional
dataFlow: enum("IN", "OUT", "INOUT", "NONE") # @optional
default: [ <string>, ... ] # @optional
minLength: <integer> # @optional
maxLength: <integer> # @optional
item: # @optional
  allowedValues: [ <string>, ... ] # @optional
  minLength: <integer> # @optional
  maxLength: <integer> # @optional
userInterface: # @optional
   control: enum("CHOOSE_INPUT_FILE_LIST", "CHOOSE_OUTPUT_FILE_LIST",
                 "CHOOSE_DIRECTORY_LIST", "HIDDEN") # @optional
   label: <UserInterfaceLabelStringValue> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
   fileFilters: [ <JobPathParameterFileFilter>, ... ] # @optional
   fileFilterDefault: <JobPathParameterFileFilter> # @optional
```

Where:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *objectType* — The type of object the paths represent; either FILE or DIRECTORY. Default is DIRECTORY.
4. *dataFlow* — Whether the objects the paths represent serve as input, output or both for the Job. Default is NONE.
5. *default* — Default value to use for the parameter if the submission does not include a value for it.
   Each element is resolved by the rules for the *default* of a
   [`<JobPathParameterDefinition>`](#22-jobpathparameterdefinition), applied to that element. It is an error
   if any element violates them. In a document that lists the `ENV_PARAMS` extension, template validation also checks
   each element as the *default* of a `<JobPathParameterDefinition>` says, so `['renders', 'D:\renders']` is an error.
   An empty list is a valid default.
6. *minLength*/*maxLength* — Constrain the number of paths in the list.
7. *item* — Constraints for each item in the list. As for a `<JobPathParameterDefinition>`, template validation
   checks each element of *default* as written, and job creation checks each element after it has been joined
   with the Job Template's directory (for a default) or the current working directory (for a submitted relative
   value).
    1. *allowedValues* — An array of the values that each item is allowed to be.
    2. *minLength*/*maxLength* — Constrain the string length of each path.
8. *userInterface* — User interface properties for this parameter.
    1. *control* — The user interface control to use. The default depends on *objectType* and *dataFlow*:
       If *objectType* is FILE and *dataFlow* is "OUT", default is "CHOOSE_OUTPUT_FILE_LIST".
       If *objectType* is FILE otherwise, default is "CHOOSE_INPUT_FILE_LIST".
       If *objectType* is DIRECTORY, default is "CHOOSE_DIRECTORY_LIST".
        1. "CHOOSE_INPUT_FILE_LIST" — A list of input file choice controls.
        2. "CHOOSE_OUTPUT_FILE_LIST" — A list of output file choice controls.
        3. "CHOOSE_DIRECTORY_LIST" — A list of directory choice controls.
        4. "HIDDEN" — This hides the parameter from the user interface.
    2. *label* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    4. *fileFilters* — File filters for the file choice dialog (only for CHOOSE_INPUT_FILE_LIST/CHOOSE_OUTPUT_FILE_LIST).
    5. *fileFilterDefault* — Default file filter for the file choice dialog.

The value of a Job Parameter of this type is referenced in format strings as:

1. `Param.<name>` — Returns a `list[path]` type value with path mapping applied.
2. `RawParam.<name>` — Returns a `list[string]` type value holding each element after it has been joined
   as described under *default*, without path mapping.
3. `Param.<name>[i]` — Returns the i-th element as `path`.
4. `len(Param.<name>)` — Returns the count of elements.

Each element of a `LIST[PATH]` value is processed as the value of a `PATH` parameter is: a relative element of a
submitted value is joined with the current working directory of the submission, a relative element of the
*default* is joined with the Job Template's directory, and path mapping rules are applied to each element
independently.

### 2.13. `<JobListIntParameterDefinition>` `@extension EXPR`

Defines a job parameter that accepts a list of integer values.

```yaml
name: <Identifier>
type: "LIST[INT]"
description: <Description> # @optional
default: [ <integer> | <intstring>, ... ] # @optional
minLength: <integer> # @optional
maxLength: <integer> # @optional
item: # @optional
  allowedValues: [ <integer> | <intstring>, ... ] # @optional
  minValue: <integer> | <intstring> # @optional
  maxValue: <integer> | <intstring> # @optional
userInterface: # @optional
   control: enum("SPIN_BOX_LIST", "HIDDEN") # @optional
   label: <UserInterfaceLabelStringValue> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
   singleStepDelta: <positiveint> # @optional
```

Where:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *default* — Default value to use for the parameter if the submission does not include a value for it.
4. *minLength*/*maxLength* — Constrain the number of items in the list.
5. *item* — Constraints for each item in the list.
    1. *allowedValues* — An array of the values that each item is allowed to be.
    2. *minValue*/*maxValue* — Constrain the value of each integer item.
6. *userInterface* — User interface properties for this parameter.
    1. *control* — The user interface control to use when editing this parameter. The default, if not provided, is "SPIN_BOX_LIST".
        1. "SPIN_BOX_LIST" — A list of integer editing controls.
        2. "HIDDEN" — This hides the parameter from the user interface.
    2. *label* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    4. *singleStepDelta* — How much the value changes for a single step modification.

Each item of a value given for this parameter when a Job is created, each item of *default* and
*item.allowedValues*, and *item.minValue* and *item.maxValue* may be an integer or an `<intstring>` (see
[Numeric strings](#75-numeric-strings)). For example, `[1, " 2 "]` is the list `[1, 2]`.

The value of a Job Parameter of this type is referenced in format strings as:

1. `Param.<name>` — Returns a `list[int]` type value.
2. `Param.<name>[i]` — Returns the i-th element as `int`.
3. `len(Param.<name>)` — Returns the count of elements.

### 2.14. `<JobListFloatParameterDefinition>` `@extension EXPR`

Defines a job parameter that accepts a list of floating-point values.

```yaml
name: <Identifier>
type: "LIST[FLOAT]"
description: <Description> # @optional
default: [ <float> | <floatstring>, ... ] # @optional
minLength: <integer> # @optional
maxLength: <integer> # @optional
item: # @optional
  allowedValues: [ <float> | <floatstring>, ... ] # @optional
  minValue: <float> | <floatstring> # @optional
  maxValue: <float> | <floatstring> # @optional
userInterface: # @optional
   control: enum("SPIN_BOX_LIST", "HIDDEN") # @optional
   label: <UserInterfaceLabelStringValue> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
   decimals: <integer> # @optional
   singleStepDelta: <positivefloat> # @optional
```

Where:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *default* — Default value to use for the parameter if the submission does not include a value for it.
4. *minLength*/*maxLength* — Constrain the number of items in the list.
5. *item* — Constraints for each item in the list.
    1. *allowedValues* — An array of the values that each item is allowed to be.
    2. *minValue*/*maxValue* — Constrain the value of each float item.
6. *userInterface* — User interface properties for this parameter.
    1. *control* — The user interface control to use when editing this parameter. The default, if not provided, is "SPIN_BOX_LIST".
        1. "SPIN_BOX_LIST" — A list of floating point editing controls.
        2. "HIDDEN" — This hides the parameter from the user interface.
    2. *label* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    4. *decimals* — The number of places editable after the decimal point.
    5. *singleStepDelta* — How much the value changes for a single step modification.

Each item of a value given for this parameter when a Job is created, each item of *default* and
*item.allowedValues*, and *item.minValue* and *item.maxValue* may be a number or a `<floatstring>` (see
[Numeric strings](#75-numeric-strings)). An item of a value or of *default* given as a `<floatstring>` keeps the text
it was written with, without the white space around it, as in
[Float Value Pass-Through](2026-02-Expression-Language#134-float-value-pass-through). For example, given
`[" 1.00 ", "2.50"]`, `{{Param.<name>[0]}}` resolves to `1.00`, and with `default: [1.5, "2.50"]`,
`{{Param.<name>[1]}}` resolves to `2.50`.

The value of a Job Parameter of this type is referenced in format strings as:

1. `Param.<name>` — Returns a `list[float]` type value.
2. `Param.<name>[i]` — Returns the i-th element as `float`.
3. `len(Param.<name>)` — Returns the count of elements.

### 2.15. `<JobListBoolParameterDefinition>` `@extension EXPR`

Defines a job parameter that accepts a list of boolean values.

```yaml
name: <Identifier>
type: "LIST[BOOL]"
description: <Description> # @optional
default: [ <bool>, ... ] # @optional
minLength: <integer> # @optional
maxLength: <integer> # @optional
userInterface: # @optional
   control: enum("CHECK_BOX_LIST", "HIDDEN") # @optional
   label: <UserInterfaceLabelStringValue> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
```

Each list item accepts the same values as [`<JobBoolParameterDefinition>`](#29-jobboolparameterdefinition):
- JSON/YAML boolean literals: `true`, `false`
- Integer or float `1` or `1.0` (true), `0` or `0.0` (false)
- Case-insensitive strings representing true: `"true"`, `"yes"`, `"on"`, `"1"`
- Case-insensitive strings representing false: `"false"`, `"no"`, `"off"`, `"0"`

Where:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *default* — Default value to use for the parameter if the submission does not include a value for it.
4. *minLength*/*maxLength* — Constrain the number of items in the list.
5. *userInterface* — User interface properties for this parameter.
    1. *control* — The user interface control to use when editing this parameter. The default, if not provided, is "CHECK_BOX_LIST".
        1. "CHECK_BOX_LIST" — A list of checkbox controls.
        2. "HIDDEN" — This hides the parameter from the user interface.
    2. *label* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).

The value of a Job Parameter of this type is referenced in format strings as:

1. `Param.<name>` — Returns a `list[bool]` type value.
2. `Param.<name>[i]` — Returns the i-th element as `bool`.
3. `len(Param.<name>)` — Returns the count of elements.

### 2.16. `<JobListListIntParameterDefinition>` `@extension EXPR`

Defines a job parameter that accepts a nested list of integer values. This enables use cases
like representing graph adjacency lists for task-task dependencies.

```yaml
name: <Identifier>
type: "LIST[LIST[INT]]"
description: <Description> # @optional
default: [ [ <integer> | <intstring>, ... ], ... ] # @optional
minLength: <integer> # @optional
maxLength: <integer> # @optional
item: # @optional
  minLength: <integer> # @optional
  maxLength: <integer> # @optional
  item: # @optional
    allowedValues: [ <integer> | <intstring>, ... ] # @optional
    minValue: <integer> | <intstring> # @optional
    maxValue: <integer> | <intstring> # @optional
userInterface: # @optional
   control: enum("HIDDEN") # @optional
   label: <UserInterfaceLabelStringValue> # @optional
   groupLabel: <UserInterfaceLabelStringValue> # @optional
```

Where:

1. *name* — The name by which the parameter is referenced. See: [&lt;Identifier&gt;](#71-identifier).
2. *description* — A description to apply to the parameter. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *default* — Default value to use for the parameter if the submission does not include a value for it.
4. *minLength*/*maxLength* — Constrain the number of inner lists.
5. *item* — Constraints for each inner list.
    1. *minLength*/*maxLength* — Constrain the size of each inner list.
    2. *item* — Constraints for each integer in the inner list.
        1. *allowedValues* — An array of the values that each integer is allowed to be.
        2. *minValue*/*maxValue* — Constrain the value of each integer.
6. *userInterface* — User interface properties for this parameter.
    1. *control* — The only supported control is "HIDDEN", which hides the parameter from the user interface.
    2. *label* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).
    3. *groupLabel* — See: [&lt;UserInterfaceLabelStringValue&gt;](#26-userinterfacelabelstringvalue).

Each integer in an inner list of a value given for this parameter when a Job is created or of *default*, each item of
*item.item.allowedValues*, and *item.item.minValue* and *item.item.maxValue* may be an integer or an `<intstring>` (see
[Numeric strings](#75-numeric-strings)). For example, `[[1, " 2 "], ["3"]]` is `[[1, 2], [3]]`.

The value of a Job Parameter of this type is referenced in format strings as:

1. `Param.<name>` — Returns a `list[list[int]]` type value.
2. `Param.<name>[i]` — Returns the i-th element as `list[int]`.
3. `Param.<name>[i][j]` — Returns the j-th element of the i-th list as `int`.
4. `len(Param.<name>)` — Returns the count of outer list elements.
5. `len(Param.<name>[i])` — Returns the count of inner list elements.

## 3. `<StepTemplate>`

A `<StepTemplate>` defines a single Step in the Job; the action(s) that it takes, its dependencies, the parameter space
that maps to the Step's Tasks, and its runtime environment and requirements.

A `<StepTemplate>` is the object:

```yaml
name: <StepName>
description: <Description> # @optional
let: <LetBindings> # @optional @extension EXPR
dependencies: [ <StepDependency>, ... ] # @optional
stepEnvironments: [ <Environment>, ... ] # @optional
hostRequirements: <HostRequirements> # @optional
parameterSpace: <StepParameterSpaceDefinition> # @optional
script: <StepScript>
```

Where:

1. *name* — The name to identify the Step within the Job. Each Step within a Job Template must have name that differs from
   the names of all other Steps in the same Job Template. See: [&lt;StepName&gt;](#31-stepname).
2. *description* — A description to apply to the step. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *let* — An ordered list of expression bindings evaluated once per step. Bound names are available in
   *stepEnvironments*, *hostRequirements*, *parameterSpace*, and *script* fields, and with the `ENV_PARAMS` extension in
   the *parameters* values and *enableIf* of *dependencies* entries. See: [&lt;LetBindings&gt;](#36-letbindings).
4. *dependencies* — A list of the dependencies of this Step. These dependencies must be resolved before the Tasks of the
   Step run. A dependency on a Step is resolved before the Tasks are scheduled, and so, with the `SERVICE` extension, is
   one on a Service, which must be READY. With the `ENV_PARAMS` extension, an entry may instead name an Environment for
   the Step's Sessions to enter, with the Step's parameter values for it, before they run the Step's Tasks. Such an
   entry is resolved in each Session, so it does not delay scheduling. See: [&lt;StepDependency&gt;](#32-stepdependency)
    * Minimum number of elements: If provided, then this list must contain at least one element.
    * Maximum number of elements: There is no maximum defined, though implementations may choose to constrain the number of
    dependencies. With the `ENV_PARAMS` extension, an implementation that constrains it must accept a Step with at
    least 50 *environment* entries, besides its entries that name Steps or, with the `SERVICE` extension, Services.
5. *stepEnvironments* — An ordered list of the environments that are required to run Tasks in this Step.
  These are entered in the order provided at the start of every Session for Tasks in the Step, and exited in the reverse
  order at the end of those Sessions. With the `ENV_PARAMS` extension, one whose *enableIf* is `false` for the Step is
  not entered.
  See: [&lt;Environment&gt;](#4-environment).
    * Constraints:
        1. No two Environments in this list may have the same value for the `name` property.
        2. The Environments defined in this list must not have the same `name` as a Job Environment defined in the same
           Job Template.
        3. With the `SERVICE` extension, see [&lt;Environment&gt;](#4-environment) item 8 constraint 4.
    * Note: The scope of a Step Environment's `name` is the Step that defines it. Different Steps may each define a
      Step Environment with the same `name`; a Session only ever contains the Step Environments of a single Step, so
      these names never collide.
6. *hostRequirements* — Describes the requirements on Worker host's capabilities that must be satisfied for the Task(s) of
   the Step to be scheduled to the host. See: [&lt;HostRequirements&gt;](#33-hostrequirements).
7. *parameterSpace* — Defines the parameterization of the Step's action; the available parameters, the values that they
   take on, and how those parameters' values are combined to produce the Tasks of the Step. Absent this property the Step
   is run a single time.
8. *script* — The action that is taken by this Step's Tasks when they are run on a Worker host.

With the `SERVICE` extension, a Step's *dependencies* may also name Services (see
[&lt;StepDependency&gt;](#32-stepdependency)). A Step need not repeat a Step dependency that a Service it lists already
carries for the Step to be ordered after it. Listing it too has one effect: when a `RERUN` returns that Step, the
listing Step returns to pending with it, whatever the Service's *completedTasks* ([How Jobs Are
Run](How-Jobs-Are-Run#service-failure-and-restart) step 7).

### 3.1. `<StepName>`

A string subject to the following constraints:

1. Allowed characters: Any unicode character except those in the Cc unicode character category.
2. Minimum length: 1 character.
3. Maximum length: 64 characters. 512 characters if using the
`FEATURE_BUNDLE_1` extension.

### 3.2. `<StepDependency>`

This entity is used by the template author to specify a Step in the same Job that a Step depends upon. With the
`ENV_PARAMS` extension, it may instead specify an Environment that the Step requests, with values that the Step supplies
for the Environment's parameters. With the `SERVICE` extension, it may also specify a Step that a Service depends upon,
or a Service that a Step, a Service, a Job Environment, or an Environment Template's *environment* depends upon, or an
Environment that a Service requests, as a Step does. It appears in the *dependencies* of a
[&lt;StepTemplate&gt;](#3-steptemplate) and, with the `SERVICE` extension, of a
[&lt;Service&gt;](#9-service-extension-service) and of an [&lt;Environment&gt;](#4-environment) other than a Step
Environment.

A `<StepDependency>` is one of the objects:

```yaml
# <StepDependency> is one of:
dependsOn: "<StepName>"
```

```yaml
# @extension ENV_PARAMS
step: "<StepName>"
```

```yaml
# @extension ENV_PARAMS
environment: "<EnvironmentName>"
required: <bool> # @optional
enableIf: <Expression> # @optional @expr bool
parameters: <EnvironmentParameterValues> # @optional
```

```yaml
# @extension SERVICE
service: "<ServiceName>"
```

Where:

1. *dependsOn* — Provides the name of another step in the same job upon which this step depends. The Task(s) of this
   Step may be scheduled only when the depended-upon Step has fully completed successfully. With the `SERVICE`
   extension, a Service may also list a Step; the dependency is satisfied when that Step has completed successfully.
2. *step* — A synonym of *dependsOn*. An entry `step: X` means exactly what `dependsOn: X` means, and every rule for a
   *dependsOn* entry applies to it. A *step* entry and a *dependsOn* entry that name the same Step are two entries that
   name one Step. Available with the `ENV_PARAMS` extension.

   > **NOTE:** A future major version of this specification can remove *dependsOn* in favor of *step*. A Job Template
   > that lists `ENV_PARAMS` should prefer *step*.

3. *environment* — The name of an Environment that this Step requests. The name resolves to the entry of the same Job
   Template's *jobEnvironments* with that `name`, if there is one. Otherwise it resolves to an *external Environment*:
   the `environment` of an Environment Template that the scheduler attaches to the submission, matched by `name` when
   the Job is created (see [Resolving External Environments](#321-resolving-external-environments)). The name of a
   disabled entry resolves in the same way. An enabled entry asks for the Environment, entered with the entry's values.
   The Environment's *activation*, *enableIf*, and *exclusiveGroup* decide whether the Step's Sessions enter it (see
   [&lt;Environment&gt;](#4-environment)). The entry is met when the Step's Sessions enter
   the Environment, before they run the Step's Tasks, so it does not delay scheduling them. It does not change the
   position of the Environment in the order a Session enters its Environments. Available with the `ENV_PARAMS`
   extension. The other fields of this form are:
    1. *required* — Whether the Environment must be present. Default `true`. When `false` and the name resolves to no
       Environment when the Job is created, the entry has no effect, and the Step's Sessions run without that
       Environment. Otherwise *required* concerns only whether the name resolves to an Environment. It does not change
       how constraints 5 and 6 check the entry's *parameters*. An enabled entry with `required: true` whose Environment
       the Step's Sessions do not enter, because the Environment's own *enableIf* is `false` for the Step or because an
       earlier Environment of its *exclusiveGroup* supersedes it, is not an error, and the Step runs without it.
       Implementations may warn when this happens.
    2. *enableIf* — Whether this entry is in effect. An [expression field](#76-expression-fields) of type `bool`. The
       values it may reference are given in the [`ENV_PARAMS` Scope Summary](#732-env_params-scope-summary). It is
       evaluated when the Job is created, before the entry's name is resolved. A `null` result is an error. If omitted,
       the entry is enabled. Where it is `false`, the entry is *disabled*. A disabled entry requests nothing and
       supplies no values. Its *parameters* are not checked: constraints 5 and 6 do not apply to it, so a key that the
       Environment does not declare, or a value that it would reject, is not an error. A disabled entry whose name
       resolves to no Environment has no effect, whatever *required* says. Nor does one whose name resolves to an
       Environment without `ENV_PARAMS` active ([&lt;Environment&gt;](#4-environment) *activation*). Otherwise its
       effect depends on the *activation* of the Environment it names:
        * `ON_REQUEST` — The Step does not request the Environment, as if the entry were absent.
        * `BY_DEFAULT` — The Step *declines* the Environment. Its Sessions do not enter it, exactly as for an
          `ON_REQUEST` Environment that the Step does not request. The Environment's *enableIf* is not evaluated for the
          Step, and its *hostRequirements* are not resolved for it. Constraint 7, the checks of the Step's effective
          values, and the Environment's *hostRequirements* do not apply to the Step. If no Step evaluates the
          *enableIf*, or none resolves the *hostRequirements*, they are evaluated once for the Job
          ([&lt;Environment&gt;](#4-environment) items 5 and 6).
        * `ALWAYS` — An error (see [&lt;Environment&gt;](#4-environment) *activation*).
    3. *parameters* — The values this Step supplies, keyed by the names in the Environment's *envParameterDefinitions*
       (see [&lt;EnvironmentParameterDefinition&gt;](#45-environmentparameterdefinition-extension-env_params)). A
       parameter that the entry omits takes its `default`. If *parameters* is not provided, the entry supplies no
       values, and it still requests the Environment.

4. *service* — The name of a Service of the same document's `services` or, in a Job Template, of its `externalServices`.
   The dependency is satisfied when the Service is READY (see [How Jobs Are Run](How-Jobs-Are-Run#service-lifecycle)).
   Listing a Service puts the listing Step in the Service's scope. A Service or an Environment that lists it instead
   contributes Steps to the scope, as [Service scope](#91-service-scope) gives: the Steps in that Service's own scope,
   or those whose Sessions enter that Environment. Listing a Service also makes its values visible to the listing entity
   (see [Value References](#731-value-references)).

`<EnvironmentParameterValues>` is a map from [&lt;Identifier&gt;](#71-identifier) to `<EnvironmentParameterValue>`:

```yaml
<Identifier>: <EnvironmentParameterValue>, # @fmtstring
...
```

An `<EnvironmentParameterValue>` is one of:

* A literal of the parameter's type, written as the `default` of a
  [&lt;JobParameterDefinition&gt;](#2-jobparameterdefinition) of the same type is written: a string, an integer or
  `<intstring>`, a float or `<floatstring>`, a boolean, or a list.
* A [Format String](#73-format-strings) resolved when the Job is created. The values it may reference are given in the
  [`ENV_PARAMS` Scope Summary](#732-env_params-scope-summary). A value that is a single `{{ }}` expression is evaluated
  with the parameter's type as its target type, except that a string it gives a PATH or LIST[PATH] parameter, alone or
  in a list, keeps its text ([§4.5](#45-environmentparameterdefinition-extension-env_params) item 3). Any other format
  string resolves to a string. The string is converted to the parameter's type as a submitted Job Parameter value of
  that type would be, except that a PATH value is neither joined with any directory nor normalized. A list-typed
  parameter has no string form, so its value must be a list literal or a single `{{ }}` expression.

Constraints:

1. Exactly one of *dependsOn*, *step*, *environment*, or, with the `SERVICE` extension, *service* must be present.
   *required*, *enableIf*, and *parameters* are permitted only with *environment*.
2. *environment* must not name a *stepEnvironments* entry of the same Step.
3. No two *environment* entries of one *dependencies* list may name the same Environment.
4. *parameters*, if provided, must contain at least one entry and at most 50 entries.
5. Every key of *parameters* must name a parameter declared in the named Environment's *envParameterDefinitions*. An
   Environment that declares none, including an Environment without `ENV_PARAMS` active
   ([&lt;Environment&gt;](#4-environment) *activation*), accepts an entry with no *parameters* and rejects one with any.
   This holds whatever the entry's *required* says. The error names the entry, the Environment, and the key.
6. Every value must be valid for the parameter it supplies: of its type, within its `allowedValues`, `minLength`,
   `maxLength`, `minValue`, `maxValue`, and `item` constraints, and within the length limit of
   [§4.5](#45-environmentparameterdefinition-extension-env_params) item 5.
7. For every Environment that *applies* to a Step, the Step must supply every parameter that has no `default`. An
   Environment applies to a Step when its *activation* is `ALWAYS`, when it is `BY_DEFAULT` and the Step does not
   decline it with a disabled entry, and when it is `ON_REQUEST` and an enabled entry of the Step requests it. An
   Environment without `ENV_PARAMS` active applies to every Step, and so, in a Job Template that does not list
   `ENV_PARAMS`, do its Job Environments and every attached Environment from an Environment Template that does not list
   `ENV_PARAMS` ([&lt;Environment&gt;](#4-environment) *activation*). A Step Environment applies only to its own Step.
   Whether an Environment applies to a Step does not depend on the Environment's own *enableIf* or on its
   *exclusiveGroup*. So a parameter that the Step does not supply is an error in the Step's definition even where the
   Environment turns out to be disabled for the Step (see [§3.2.2](#322-effective-environment-parameter-values)).
8. *required* must not be `false` on an entry that names a *jobEnvironments* entry.
9. *enableIf* is an expression field of type `bool` (see [§7.6](#76-expression-fields)).

Constraints 1–4, 8, and 9, and with the `SERVICE` extension constraints 10 and 11, are checked at template validation.
Constraint 3 applies to entries as written, enabled or not, so two entries for one Environment with complementary
*enableIf* conditions are an error. Constraints 5 and 6 apply only to an enabled entry, and constraint 6 only where the
Environment is not disabled for the Step ([§3.2.2](#322-effective-environment-parameter-values) items 1 and 3). They are
checked:

1. At template validation, for an entry that names a *jobEnvironments* entry and whose *enableIf* is absent or known
   there to be `true` ([§7.6](#76-expression-fields) rule 5), and, for constraint 6, where
   [§3.2.2](#322-effective-environment-parameter-values) item 1 says the Environment is known not to be disabled for the
   Step. Constraint 6 is checked there against literal values; an error in another value is reported before the Job is
   created only as §7.6 rule 6 says.
2. When the Job is created, for every entry whose *enableIf* is absent or resolves to `true`, once format strings are
   resolved and external Environments are known.

The keys and values of an entry that is enabled when the Job is created are checked then (item 2). For an entry whose
*enableIf* is not known at template validation, an error in them is reported before then only as
[§7.6](#76-expression-fields) rule 6 says.

Constraint 7 depends only on the Step's entries, the Environments' *activation*, and which parameters have a `default`.
It is checked at template validation for the *jobEnvironments* entries, and when the Job is created for every
Environment, before any Environment's *enableIf* is evaluated ([§7.4.1](#741-job-creation-with-env_params) step 5). At
template validation it is checked for a Step and an Environment when the *enableIf* of each of the Step's entries that
names the Environment is known, which is what [§7.4](#74-template-processing-stages) requires for constraint 7, and
otherwise an error is reported only as §7.6 rule 6 says. Any other check that depends on whether an entry is enabled or
an Environment is disabled is made at template validation where §7.4 says, and otherwise when the Job is created; §7.6
rule 6 says when its error should be reported earlier.

For an *environment* entry that names no *jobEnvironments* entry, template validation can check only constraints 1–4, 8,
and 9, and that each value has one of the forms of an `<EnvironmentParameterValue>`. A validator that is given the
Environment Templates a scheduler will attach can resolve the entry as [§3.2.1](#321-resolving-external-environments)
describes. It can then check constraints 5–7 before the Job is created.

> **NOTE:** Instead of two entries for one Environment with complementary *enableIf* conditions, write one entry whose
> values are conditional.

`SERVICE` requires `ENV_PARAMS`, so every document that lists `SERVICE` may use the *step* and *environment* forms. An
*environment* entry, with its *required*, *enableIf*, and *parameters*, is permitted in the *dependencies* of a Step
and of a Service, and not in those of an Environment, which does not request another Environment. A Service's
*environment* entries work exactly as a Step's do, with "Step" read as "Service": they request, decline, and supply
values to Environments, and the Service is held to the same rules. Which Environments a Service's entries can name is
given in [&lt;Environment&gt;](#4-environment) item 8, the values they may read in
[&lt;Service&gt;](#9-service-extension-service) item 4, and how the entries of a Service of an Environment Template
resolve, and the `required: false` rule for them, in [Environment Template](#12-environment-template) item 6
constraint 5. Wherever the `ENV_PARAMS` rules speak of a Step's entries, effective values, set of Environments, or
Sessions, as [§3](#3-steptemplate) item 4 on how many *environment* entries an implementation must accept,
[§3.2.1](#321-resolving-external-environments), [§3.2.2](#322-effective-environment-parameter-values),
[§3.3](#33-hostrequirements), [&lt;Environment&gt;](#4-environment) items 3–7 and the bullets after its item list on
what is known before the Job is created, [§4.5](#45-environmentparameterdefinition-extension-env_params),
[§7.4](#74-template-processing-stages), [§7.4.1](#741-job-creation-with-env_params), and [§7.6](#76-expression-fields)
rule 6 do, they apply in the same way to a Service and its Sessions, over the Environments that
[&lt;Environment&gt;](#4-environment) item 8 makes available to it (for an attached Service with an empty scope, see
[§1.2.2](#122-services-from-environment-templates)). Wherever the `ENV_PARAMS` rules say what happens to an *enableIf*
that is evaluated for no Step, or *hostRequirements* that are resolved for no Step, as
[&lt;Environment&gt;](#4-environment) items 5 and 6 and [§7.4.1](#741-job-creation-with-env_params) steps 6 and 8 do,
an evaluation or resolution for a Service counts as one for a Step. No Environment's *enableIf* is evaluated, and no
*hostRequirements* are resolved, for an attached Service with an empty scope; its entries' own *enableIf* still are
([§7.4.1](#741-job-creation-with-env_params) step 2, [§1.2.2](#122-services-from-environment-templates)). With the
`SERVICE` extension, these constraints also apply:

10. *dependsOn* must name a Step of the same Job Template, and *service* a Service of the same document's `services` or,
    in a Job Template, of its `externalServices`; neither may name the entity listing it.
11. No two entries of one *dependencies* list may name the same Step or the same Service. This rule and constraint 3,
    that no two *environment* entries name the same Environment, are separate rules about separate keys: a Step, a
    Service, and an Environment may share a name, and an entry's key says which it means.
12. The *dependencies* lists of a Job Template's Steps, Services, and Job Environments and, in the combined Job, those
    of the attached documents ([§1.2.2](#122-services-from-environment-templates) item 1) form one graph whose nodes are
    the Steps and Services. Its edges run from each entity to each *dependsOn*, *step*, and *service* entry in its list
    (Step to Step, Step to Service, Service to Step, and Service to Service), and from each Step and each Service whose
    Sessions enter a Job Environment to each Service that Environment lists (see [&lt;Environment&gt;](#4-environment)
    item 8 and [Service scope](#91-service-scope) rule 3). An *environment* entry is not an edge of its own and orders
    nothing, but it decides which Sessions enter an Environment, and so which edges of the second kind exist. That graph
    must be acyclic, with no exception: a Service `X` whose Sessions enter an Environment that lists `X`, whether by the
    Environment's *activation* or through `X`'s own *environment* entry, is the cycle `X` → `X`, and so are two Services
    whose Sessions each enter a client Environment of the other. Keeping the graph acyclic is the template author's
    responsibility. A cycle is rejected naming it, and naming the Environment for an edge that comes from entering one:
    at template validation when every edge in it is known then, by the bullets of [&lt;Environment&gt;](#4-environment)
    on what is known before the Job is created, under which a Job Environment with an `exclusiveGroup` is not known to
    be entered without the Environment Templates, and otherwise when the Job is created. A Service enters only the
    Environments of its own document and of earlier ones, so no edge points from a document to a later one and a cycle
    never spans documents.

#### 3.2.1. Resolving External Environments

When a Job is created from a Job Template and zero or more Environment Templates, each *environment* entry that names no
*jobEnvironments* entry of the Job Template is resolved against the attached Environment Templates. Disabled entries
are resolved too (see *enableIf* in [&lt;StepDependency&gt;](#32-stepdependency)). The rules are:

1. If exactly one attached Environment Template's `environment` has the entry's name, the entry refers to it. For an
   enabled entry, constraints 5 and 6 are checked against that Environment's *envParameterDefinitions*, constraint 6
   only where the Environment is not disabled for the Step ([§3.2.2](#322-effective-environment-parameter-values) item
   3), whatever *required* says. So an enabled entry that supplies a key the Environment does not declare rejects the
   submission, naming the entry, the Environment, and the key, even with `required: false`. That includes every key for
   an Environment that declares no *envParameterDefinitions*, such as an Environment without `ENV_PARAMS` active
   ([&lt;Environment&gt;](#4-environment) *activation*), as constraint 5 says. These checks are not made for an attached
   Service's entries when the Service's scope is empty ([§1.2.2](#122-services-from-environment-templates)).
2. If none does, then for an enabled entry with `required: true`, the submission must be rejected, naming the entry and
   the missing Environment. Any other entry is ignored.
3. If two or more do, then for an enabled entry, the submission must be rejected, naming the entry and the ambiguous
   name. A disabled entry refers to each of them, and has the effect of a disabled entry on each (see *enableIf* in
   [&lt;StepDependency&gt;](#32-stepdependency)): it declines each one whose *activation* is `BY_DEFAULT`, has no effect
   on an `ON_REQUEST` one or on an Environment without `ENV_PARAMS` active ([&lt;Environment&gt;](#4-environment)
   *activation*), and is an error for an `ALWAYS` one.
4. An attached Environment with the same name as a *jobEnvironments* entry is not reachable by name from the Job
   Template. Implementations should warn when they see one. Constraint 7 still applies to it, and no entry can supply
   its parameters or decline it. So with `activation: ALWAYS` or `BY_DEFAULT`, it applies to every Step, and a
   parameter without a `default` rejects the submission ([&lt;StepDependency&gt;](#32-stepdependency) constraint 7).
   With `activation: ON_REQUEST`, it applies to no Step.
5. Likewise, an attached Environment with the same name as a *stepEnvironments* entry of a Step is not reachable by name
   from that Step (constraint 2). Other Steps of the Job reach it as usual.

Each enabled entry that resolves applies independently of the others. When the scheduler attaches several of the
Environments a Step requests, the Step's Sessions enter all of them, each with the values its own entry supplies. The
*activation* and *enableIf* of an attached Environment decide which Sessions enter it, as for a Job Environment (see
[&lt;Environment&gt;](#4-environment)). An Environment without `ENV_PARAMS` active
([&lt;Environment&gt;](#4-environment) *activation*) is entered by every Session of the Job, and so, in a Job Template
that does not list `ENV_PARAMS`, is every attached Environment from an Environment Template that does not list
`ENV_PARAMS`. After resolution, constraint 7 is checked over the combined Job.

> **NOTE:** Every Step of the Job that an attached `ALWAYS` or `BY_DEFAULT` Environment applies to, which is every Step
> for an `ALWAYS` one and every Step that does not decline a `BY_DEFAULT` one, must supply its parameters that have no
> `default`, even where its *enableIf* disables it for the Step ([&lt;StepDependency&gt;](#32-stepdependency) constraint
> 7). An Environment Template intended for Job Templates that do not supply its parameters should therefore give every
> parameter a `default`, or use `activation: ON_REQUEST` so that only the Steps that request it must supply values.

#### 3.2.2. Effective Environment Parameter Values

For each Step and each Environment that applies to it (constraint 7), the *effective value* of every parameter of that
Environment is determined when the Job is created:

1. If an enabled *environment* entry of the Step names the Environment and supplies the parameter, the resolved value of
   that entry.
2. Otherwise, the resolved `default` of the parameter.

The effective values are part of the Job. They are checked against the parameter's definition when the Job is created,
for each Environment that is not disabled for the Step (see constraint 6, and
[&lt;EnvironmentParameterDefinition&gt;](#45-environmentparameterdefinition-extension-env_params) for PATH values and
for `default`). The Environment's *hostRequirements*, if any, are resolved for the Step with these values (see
[Combined Host Requirements](#333-combined-host-requirements)). Path mapping rules are applied to PATH-typed effective
values on the Worker Host, as they are to PATH Job Parameters.

Effective values are fixed for the Step, so with the `TASK_CHUNKING` extension every chunk of the Step's Tasks runs in
Environments entered with the same values, and chunking does not change which Sessions may run them. They are part of
the Job, which a render management system stores and may show to anyone who can see the Job. The `REDACTED_ENV_VARS`
extension redacts what an action prints after it sets a variable with `openjd_redacted_env`. It does not hide effective
values, so an effective value is not a place for a secret.

An Environment is *disabled* for a Step when its *enableIf* is `false` for the Step, or when it is superseded for the
Step by an earlier Environment of its *exclusiveGroup* ([&lt;Environment&gt;](#4-environment) *exclusiveGroup*). These
rules apply:

1. Whether an Environment is disabled for a Step is decided after constraint 7, which does not depend on it (see
   [&lt;StepDependency&gt;](#32-stepdependency) constraint 7), and before the checks of the Step's effective values for
   the Environment. At template validation it is decided where the *enableIf* is known (item 5) and, for an Environment
   with an *exclusiveGroup*, only where [&lt;Environment&gt;](#4-environment) says that the Step's Sessions are known to
   enter it or known not to enter it. Otherwise it is decided when the Job is created.
2. When the Job is created, the *enableIf* is evaluated with concrete values only, except as the end of this item says
   for a superseded Environment. Constraint 7 ensures that every parameter has an effective value. Where one has none,
   the Job is rejected under constraint 7, and an *enableIf* that reads it is not evaluated for the Step. The *enableIf*
   *reads* a parameter when its expression references `Env.Param.<name>` or `Env.RawParam.<name>`, whether or not
   evaluation reaches the reference. Each value it reads must resolve and convert to its parameter's type, and is used
   then whether or not it meets the parameter's other constraints. If a value it reads fails to resolve, such as an
   index out of range, or does not convert, the *enableIf* is not evaluated for the Step, and that value is an error
   under constraint 6, so the Job is rejected. Which other errors an implementation then reports for the Environment and
   the Step is not specified. A value that it does not read need not resolve or convert for it to be evaluated. For an
   Environment that is superseded for the Step, whose values are not checked (item 3), a value that fails to resolve or
   does not convert is not an error: the *enableIf* is still evaluated for the Step, and reads such a value as
   `unresolved[T]` of its parameter's type (see [&lt;Environment&gt;](#4-environment) *exclusiveGroup*). A missing value
   is still an error under constraint 7, and an *enableIf* that reads it is not evaluated for the Step, superseded or
   not.
3. Where the result is `false`, the Environment is disabled. The Step's Sessions do not enter it. The Step's effective
   values for it are not checked against their parameters' type and constraints. That covers constraint 6 of
   [&lt;StepDependency&gt;](#32-stepdependency), and the rule that a value for a list-typed parameter is a list literal
   or a single `{{ }}` expression, which is part of its type. Where the result is `true`, the Environment is not
   disabled, and the checks of its effective values apply, unless it is superseded.
4. A disabled Environment is still held to the checks of an entry as written: constraint 5, and the rule that each value
   is one of the forms of an `<EnvironmentParameterValue>`. So a `null` or an object is an error. Constraint 7 applies
   to it as to any Environment that applies to the Step.
5. At template validation, the *enableIf* is known when [§7.6](#76-expression-fields) rule 5 says it is. This bears
   only on which errors template validation reports ([§7.4](#74-template-processing-stages), §7.6 rule 6). When the Job
   is created, the *enableIf* is evaluated again, as item 2 says, and, if it is evaluated for no Step, once for the Job
   ([&lt;Environment&gt;](#4-environment) *enableIf*).
6. An Environment whose *activation* is `ALWAYS` cannot be disabled (see [&lt;Environment&gt;](#4-environment)
   *activation*).

Being disabled for a Step affects only which Sessions enter the Environment and the checks above. The Environment's
other fields that are resolved when the Job is created, such as an action's *timeout*, cannot read effective values
([§7.3.1](#731-value-references)). They are resolved and checked as they are without this extension, whether or not the
Environment is disabled for any Step, so a *timeout* that resolves to `0` is an error even in an Environment that no
Session enters.

Two effective values are *equal* when they have the same type and, for a value that is not a list, the same *string
form*: the text that `{{Env.RawParam.<name>}}` gives it in the Environment. Two lists are equal when they have the same
number of elements and equal elements in the same order. So two values are equal exactly when the Environment cannot
tell them apart. Values are compared as resolved when the Job is created, before any path mapping:

* An INT or a BOOL has one string form for each value, so how it was written does not matter. An INT supplied as `1`
  by one Step and as `"1"` or `" 1 "` by another resolves to the INT 1 for both, so the values are equal. A
  BOOL supplied as `true` and as `"yes"` is `true` for both. This applies to each integer of a LIST[INT] or
  LIST[LIST[INT]] and each element of a LIST[BOOL].
* A FLOAT keeps the text it was written with, without the white space around it
  ([Expression Language §1.3.4](2026-02-Expression-Language#134-float-value-pass-through), [§7.5](#75-numeric-strings)).
  So `"3.10"` and `"3.1"` are not equal, although they are the same number and the Expression Language's
  `3.10 == 3.1` is `true`, while `"3.10"` and `" 3.10 "` are equal. An expression that only copies a FLOAT keeps its
  text, so `"{{Param.V}}"` with the Job Parameter `V` given as `"3.10"` is written `3.10`. A FLOAT that an expression
  computes by an operation has no text it was written with, and neither has a FLOAT given as a YAML or JSON number
  rather than a string. Each is written as the Expression Language writes a computed float, so the number `1.50` is
  written `1.5`, equals `"1.5"`, and is not equal to `"1.50"`. This applies to each element of a LIST[FLOAT].
* A STRING is compared by its sequence of Unicode code points, with no normalization. `"é"` written as the one code
  point U+00E9 and as `e` followed by U+0301 are not equal.
* A PATH value is compared by its unmapped string, as given
  ([§4.5](#45-environmentparameterdefinition-extension-env_params) item 3). `/data/x` and `/data/./x` are not equal.
* A RANGE_EXPR value's string form is its canonical form ([§3.4.1.1.1](#34111-intrangeexpr)), so two values are equal
  when they denote the same integers. `1-3` and `1,2,3` are equal.

A render management system can therefore compare values, or key Sessions on them, by each value's type together with
its string form, and for a list the string forms of its elements in order. It needs no numeric comparison and no
canonical form of a number.

A **Session** must not run a Task of a Step unless the Environments it has entered, and not yet exited, are exactly the
Environments that Step's Sessions enter, and each of the Step's effective values for each of them is equal to the value
the Session entered it with. The Environment's `onEnter` and `onExit`, and its *variables* and wrap hooks for every Task
run while it is entered, then all use the same values. To run Tasks of a Step whose Environments or values differ, a
Session exits Environments, in the reverse of the order it entered them, and enters others, or enters the same
Environment again with that Step's values; or the render management system runs the Step in another Session (see
[How Jobs Are Run](How-Jobs-Are-Run#environment-parameters)).

### 3.3. `<HostRequirements>`

This entity is used by the template author to describe the requirements on Worker host and/or render manager's available
capabilities that must be satisfied for the Task(s) of the Step, or the Service (with the `SERVICE` extension), to be
scheduled to the host.

Each requirement corresponds to an attribute of a host or render manager that must be satisfied to allow the Step or
Service to be scheduled to the host. Some examples of concrete attributes include processor architecture (x86_64, arm64,
etc), the number of CPU cores, the amount of system memory, or available floating licenses for an application. We also
allow for user-defined whose meaning is defined by the customer; a "SoftwareConfig" requirement whose values could be
"Option1" or "Option2", for example.

There are two types of requirements: attribute and amount.

A `<HostRequirements>` is the object:

```yaml
amounts: [ <AmountRequirement>, ... ] # @optional
attributes: [ <AttributeRequirement>, ... ] # @optional
```

Where:

1. *amounts* — Defines a set of quantifiable requirements on the host that must be met and reserved for a Session running
   Tasks from this Step, or the Service Session of this Service, to be scheduled to the host.
   See: [&lt;AmountRequirement&gt;](#331-amountrequirement).
2. *attributes* — Defines a set of attributes that a host must have for a Session running Tasks from this Step, or the
   Service Session of this Service, to be scheduled to the host.
   See: [&lt;AttributeRequirement&gt;](#332-attributerequirement).

With the constraints:

1. If this object is provided in a Job Template, then at least one of the *amounts* or *attributes* properties must be
   defined. In a document that lists the `ENV_PARAMS` extension, this constraint does not apply: on a Step, an
   Environment, or, with the `SERVICE` extension, a Service, an empty object, or one whose *amounts* and *attributes*
   are empty lists, is valid and means no requirements.
2. The sum of the lengths of the *amounts* and *attributes* arrays must not exceed 50 elements.
3. No two elements in the *amounts* array may have the same value for the *name* property, after the *name* format
   strings have been resolved.
4. No two elements in the *attributes* array may have the same value for the *name* property, after the *name* format
   strings have been resolved.

With the `ENV_PARAMS` extension, an Environment may also have *hostRequirements* (see
[Combined Host Requirements](#333-combined-host-requirements)). They are resolved for each Step whose Sessions enter the
Environment. They are also resolved for a Step for which the Environment is superseded, unless its *enableIf* is `false`
for the Step, and once for the Job if they are resolved for no Step ([&lt;Environment&gt;](#4-environment) item 5).
Those two resolutions are made only so that an error in the requirements is reported: the rules of this section for one
source apply to them, the one for the Job reports an error only where it holds whatever the unresolved values are, and
their results are then discarded.

With the `ENV_PARAMS` extension, a requirement that resolves to nothing when the Job is created is discarded. This
applies to the *hostRequirements* of a Step, of an Environment, and, with the `SERVICE` extension, of a Service alike,
in a document that lists `ENV_PARAMS`. A Step's own requirements in a Job Template that does not list it keep the base
rules, even when an Environment its Sessions enter comes from a document that does:

1. An [&lt;AmountRequirement&gt;](#331-amountrequirement) whose *min* and *max* both resolve to `null` is discarded.
   Both are then omitted ([Expression Language
   §1.3.2](2026-02-Expression-Language#132-evaluation-within-template-schemas)). Only a format-string *min* or *max*,
   which needs the `FEATURE_BUNDLE_1` extension, can resolve to `null`.
2. An [&lt;AttributeRequirement&gt;](#332-attributerequirement) is discarded when it is left with neither *anyOf* nor
   *allOf*, because each of them that it has resolves to `null` and is omitted (Expression Language §1.3.2). Only an
   *anyOf* or *allOf* written as one `{{ }}` expression can resolve to `null` (see [§3.3.2](#332-attributerequirement)).
3. An *anyOf* or *allOf* that has no values after resolution is an error when the Job is created, as an empty list is
   under §3.3.2. This holds for one written as one expression whose result is an empty list. It also holds for one
   written as a list whose items all resolve to `null`, once each `null` item is skipped and each list result is
   flattened (Expression Language §1.3.2). The error names the Step, Environment, or Service and the attribute.
4. A *hostRequirements* left with no requirements once its requirements are discarded means no requirements.

Constraints 3 and 4 apply to the requirements left after discarding. A discarded requirement takes no part in the
[Combined Host Requirements](#333-combined-host-requirements). Literal text keeps the rules of §3.3.1 and §3.3.2: an
*amounts* entry written with neither *min* nor *max*, and an *anyOf* or *allOf* written as an empty list, are rejected
at template validation. The exception to constraint 1 covers only an empty object and empty *amounts* and *attributes*
lists.

#### 3.3.1. `<AmountRequirement>`

Amount requirements are the mechanism for defining a quantity of something that the Worker host or render manager needs to have
for a Step to run. They represent quantifiable things that need to be reserved to do the work — vCPUs, memory, licenses, etc. They
are always non-negative floating point valued, and a Step can require a certain amount of that capability to be able to run —
"at least 4 CPU cores" for example. Further, a quantity of each amount required are logically allocated to a Session while that
session is running on a host. A Step requiring, say, "at least 4 CPU cores", might result in a Session with 4 CPU cores allocated
to it being created on a host. Those cores are reserved for that Session while that Session is running on the host; effectively
making the number of available cores on the host 4 less for scheduling purposes during the duration of the Session. Logically
allocating amounts to Sessions is the key mechanism by which system resources can be optimally utilized through bin packing
multiple running Sessions onto hosts at the same time.

An `<AmountRequirement>` is the object:

```yaml
name: <AmountCapabilityName> # @fmtstring
min: <nonnegativefloat> # @optional
min: <nonnegativefloat> | <nonnegativefloatstring>  # @optional @fmtstring @extension FEATURE_BUNDLE_1
max: <positivefloat> # @optional
max: <positivefloat> | <positivefloatstring> # @optional @fmtstring @extension FEATURE_BUNDLE_1
```

Where:`<nonnegativefloatstring>` is a string whose value is the string
representation of a non-negative floating point or integer value in
base-10, `<positivefloatstring>` is a string whose value is the string
representation of a positive floating point or integer value in base-10, each with optional white space around it
(see [Numeric strings](#75-numeric-strings)), and:

1. *name* — Is a dotted name that identifies the specific host capability that is being required.
2. *min* — If provided, then the host must have at least the given amount of the named capability available and reserved
   for a Session running Tasks from this Step to be scheduled to the host. If not provided, then the default is 0 unless
   the specific host capability defines a minimum. Can only be a
   `<nonnegativefloatstring>` when using the extension `FEATURE_BUNDLE_1`.
3. *max* — If provided, then the host must have at most the given amount of the named capability available and reserved
   for a Session running Tasks from this Step to be scheduled to the host. Can
   only be a `<positivefloatstring>` when using the extension `FEATURE_BUNDLE_1`.

Subject to the constraint that at least one of *min* or *max* must be provided. With the `ENV_PARAMS` extension, a
requirement whose *min* and *max* both resolve to `null` is discarded instead (see [§3.3](#33-hostrequirements)).

##### 3.3.1.1. `<AmountCapabilityName>`

A [Format String](#73-format-strings) subject to the following constraints, after the format string has been resolved.

1. Minimum length: 1 character.
2. Maximum length: 100 characters.
3. Its format matches the pattern `[<Identifier>:]amount.<Identifier>[.<Identifier>]*` where:
   1. `[<Identifier>:]` denotes an optional vendor-specific prefix.
   2. This specification has reserved specific values of the first `<Identifier>` after "amount." for use in this and
      future revisions. The reserved values are: "worker", "job", "step", and "task"
4. The value is not case-sensitive - All comparisons between strings of this type must be case-insensitive comparisons.

See [&lt;Identifier&gt;](#71-identifier) for information on the `<Identifier>` substring.

This specification defines the following amount capabilities, but an implementation is allowed, and encouraged, to allow
users to define their own custom capabilities.

|**Capability Name**|**Minimum Value**|**Description**|
|---|---|---|
|amount.worker.vcpu        |1|A number of vCPUs/CPU-cores available on the host.|
|amount.worker.memory      |0|An amount of system memory available on the host. Units: MiB. |
|amount.worker.gpu         |0|A number of GPUs available on the host.|
|amount.worker.gpu.memory  |0|The lower bound of total memory provided by each GPU on the host. For example, if a host has one GPU with 4096 and one GPU with 2048, this value would be 2048. Units: MiB.|
|amount.worker.disk.scratch|0|A static amount of disk storage installed on the host for use as scratch space. Units: GiB.|

#### 3.3.2. `<AttributeRequirement>`

Attribute requirements are the mechanism for defining an abstract or concrete attribute/property the host must have for
a Step to run. They are always defined on a host as a set of strings. A Step can assert that it requires that a host have
specific value(s) of the attribute for it to be scheduled to the host.

An `<AttributeRequirement>` is the object:

```yaml
name: <AttributeCapabilityName> # @fmtstring
anyOf: [ <AttributeCapabilityValue>, ... ] # @optional @fmtstring
anyOf: [ <AttributeCapabilityValue>, ... ] | <ListExpressionString> # @optional @fmtstring @extension ENV_PARAMS
allOf: [ <AttributeCapabilityValue>, ... ] # @optional @fmtstring
allOf: [ <AttributeCapabilityValue>, ... ] | <ListExpressionString> # @optional @fmtstring @extension ENV_PARAMS
```

Where `<ListExpressionString>` is a [Format String](#73-format-strings) that is exactly one `{{ }}` expression with no
surrounding text (see also
[Expression Language §1.3.12](2026-02-Expression-Language#1312-task-parameter-range-field-extensions)), and:

1. *name* — Is a dotted name that identifies the specific host capability that is being required.
2. *anyOf* — For the Step to be scheduled to it, the host's value for the named capability must have **at least one** of
   the given values. This comparison is case-insensitive. Can only be a `<ListExpressionString>` when using the
   extension `ENV_PARAMS`.
    * Minimum number of elements: If provided, then this list must contain at least one element.
    * Maximum number of elements: The list must not contain more than 50 elements.
3. *allOf* — For the Step to be scheduled to it, the host's value for the named capability must have **all** the given
   values. This comparison is case-insensitive. Can only be a `<ListExpressionString>` when using the extension
   `ENV_PARAMS`.
    * Minimum number of elements: If provided, then this list must contain at least one element.
    * Maximum number of elements: The list must not contain more than 50 elements.

Subject to the constraint that at least one of *anyOf* or *allOf* must be provided.

With the `ENV_PARAMS` extension, an *anyOf* or *allOf* that is a `<ListExpressionString>` is evaluated when the Job is
created, with the target type `list[string]?`. A `null` result omits the field
([Expression Language §1.3.2](2026-02-Expression-Language#132-evaluation-within-template-schemas)). A list result is
checked as the list form is after resolution. Each element must satisfy
[&lt;AttributeCapabilityValue&gt;](#3322-attributecapabilityvalue), and the list must have between 1 and 50 elements.
A list has no string form, so a format string that is not exactly one `{{ }}` expression, such as `"x{{Param.A}}"`, is
an error at template validation. The expression's static type is checked against `list[string]?` at template
validation, as far as the values known then allow ([§7.4](#74-template-processing-stages)). See
[§3.3](#33-hostrequirements) for when an attribute requirement is discarded and when it is an error.

##### 3.3.2.1. `<AttributeCapabilityName>`

A [Format String](#73-format-strings) subject to the following constraints, after the format string has been resolved.

1. Minimum length: 1 character.
2. Maximum length: 100 characters.
3. Its format matches the pattern `[<Identifier>:]attr.<Identifier>[.<Identifier>]*` where:
   1. `[<Identifier>:]` denotes an optional vendor-specific prefix.
   2. This specification has reserved specific values of the first `<Identifier>` after "amount." for use in this and
      future revisions. The reserved values are: "worker", "job", "step", and "task"
4. The value is not case-sensitive - All comparisons between strings of this type must be case-insensitive comparisons.

See [&lt;Identifier&gt;](#71-identifier) for information on the `<Identifier>` substring.

This specification defines the following attribute capabilities, but an implementation is allowed, and encouraged, to
allow users to define their own custom capabilities.

|**Capability Name**|**Values**|**Description**|
|---|---|---|
|attr.worker.os.family|linux, windows, macos|The family of operating system on the host.|
|attr.worker.cpu.arch |x86_64, arm64|The architecture of the CPUs on the host.|
|attr.worker.preemptible|true, false|Whether the host's capacity may be reclaimed by the infrastructure provider while work is running on it (for example, EC2 Spot Instances). A host has at most one value of it. A host that does not advertise it has none, so a requirement of `anyOf: ["false"]` does not match such a host. Not gated by any extension: any *hostRequirements* may require it, and Workers should advertise it. Introduced in [RFC 0009](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0009-service.md).|

A host has exactly one value of each of `attr.worker.os.family` and `attr.worker.cpu.arch`, and at most one of
`attr.worker.preemptible`, so an *allOf* for any of them must have at most one element. An *allOf* written as a list of
more than one element, none of which contains `{{ }}`, is an error at template validation. Otherwise the number of
elements is checked after resolution, when the Job is created, and more than one is an error. This covers a list in
which some element contains `{{ }}`, whose values are not known before then and whose elements may resolve to `null` and
be skipped ([Expression Language §1.3.2](2026-02-Expression-Language#132-evaluation-within-template-schemas)), and, with
the `ENV_PARAMS` extension, an *allOf* written as a `<ListExpressionString>`. A custom attribute capability may have
several values.

##### 3.3.2.2. `<AttributeCapabilityValue>`

A [Format String](#73-format-strings) subject to the following constraints:

1. Minimum length: 1 character.
2. After the format string has been resolved:
    1. Max length: 100 characters
    2. Unicode alphanumeric characters in the latin character set, plus the underscore and hyphen characters.
    3. Must start with either a letter character or the underscore character.

#### 3.3.3. Combined Host Requirements

With the `ENV_PARAMS` extension, an [&lt;Environment&gt;](#4-environment) in a Job Template's *jobEnvironments* or an
Environment Template may have *hostRequirements*. The *combined host requirements* of a Step are the requirements of
the Step's own *hostRequirements* together with those of every Environment that the Step's Sessions enter. Each
Environment's requirements are resolved with the Step's effective values for that Environment (see
[§3.2.2](#322-effective-environment-parameter-values)). A Session that runs the Step's Tasks may be scheduled only to a
host that satisfies every requirement in the combined set. Every *amounts* requirement in it is reserved for the
Session.

The combined requirements are computed when the Job is created, after the Environments each Step's Sessions enter are
known. They are a conjunction: a host satisfies them when it satisfies each requirement from each source. Amounts do
not add: a Step that requires one GPU and enters an Environment that also requires one GPU reserves one GPU, not two.
Requirements from different sources may name the same capability. Names compare after resolution and ignoring case, as
in §3.3.1.1 and §3.3.2.1. For such requirements, the conjunction is equivalent to the requirements below, and an
implementation may present or store it in that form. Each form depends only on the set of requirements from all
sources, not on the order in which they are combined:

1. The [&lt;AmountRequirement&gt;](#331-amountrequirement)s that name one capability combine to one whose *min* is the
   greatest of their *min*s and whose *max* is the least of their *max*es. A bound that no source gives is omitted from
   the result, and then means what §3.3.1 says, as for a Step's own requirement. If the result's *min* exceeds its
   *max*, no host can satisfy it. The submission must then be rejected, naming the Step, the conflicting sources, and
   the capability. The sources may be the Step and an Environment, or two Environments the Step's Sessions enter.
2. The [&lt;AttributeRequirement&gt;](#332-attributerequirement)s that name one attribute combine together, whatever
   their number. A host has a set of values of an attribute (§3.3.2), and values compare ignoring case. An *anyOf*
   with one value is the same requirement as an *allOf* with that value. Let *B* be the union of every *allOf* list
   and the value of every *anyOf* with one value. *B* is the set of values a host must have.
    1. For `attr.worker.os.family` and `attr.worker.cpu.arch`, of which a host has exactly one value, and for
       `attr.worker.preemptible`, of which it has at most one, the requirements are equivalent to one *anyOf* whose
       values are those in every *anyOf* and every *allOf* list. If no value is in all of them, no host can satisfy the
       requirements. The submission must then be rejected, naming the Step, the sources that name the attribute, and the
       attribute. No smaller set of sources need be at fault: *anyOf* `[a, b]`, `[b, c]`, and `[a, c]` share no value,
       though every two of them do.
    2. For any other attribute, the requirements are equivalent to one *allOf* of the values of *B*, if *B* is not
       empty, together with each *anyOf* of two or more values that contains no value of *B*. An *anyOf* that does
       contain one is implied by the *allOf*. A host may have any set of values, so these requirements can always be
       satisfied, and combining them is never an error. For example, *anyOf* `[a]` from one source and *anyOf* `[b]`
       from another are *allOf* `[a, b]`, which a host with both values satisfies.

The constraints of [§3.3](#33-hostrequirements) on list length and on duplicate names apply to each source's
*hostRequirements* separately, not to the combined set. Combining them adds no error other than the conflicts in items 1
and 2.1, with one exception: an implementation may reject a Job in which a Step's combined requirements, in the form
above, name more distinct capabilities than a limit that the implementation documents. Capabilities are counted by name
after the sources are combined, so a capability that several sources name counts once. That limit must be at least 50,
the number a Step's own *hostRequirements* may have. Before the sources are combined, requirements that resolve to
nothing are discarded from each source, and the errors that §3.3 item 3 and §3.3.2.1 give for one source are reported
(see [§3.3](#33-hostrequirements)).

An Environment's *hostRequirements* apply only to the Sessions that enter it. A Step gets none of an Environment's
requirements when its Sessions do not enter the Environment, for any of the reasons that
[&lt;Environment&gt;](#4-environment) *activation*, *enableIf*, and *exclusiveGroup* give, or because a `required:
false` entry resolved to nothing. Requirements resolved only to report their errors, for a Step for which the
Environment is superseded or once for the Job ([§3.3](#33-hostrequirements)), take no part in the combined set, so they
cannot conflict with any other source.

### 3.4. `<StepParameterSpaceDefinition>`

The step parameter space defines the task parameters that are substituted into the `<StepScript>`
to produce all the tasks to run. A `<StepParameterSpaceDefinition>` is the object:

```yaml
taskParameterDefinitions: [ <TaskParameterDefinition>, ... ]
combination: <CombinationExpr> # @optional
```

Where:

1. *taskParameterDefinitions* — This is a list that defines the task parameters over which the Step's script is
   parameterized. Each task parameter defines its name, type, and the range of values that it takes.
   When the `TASK_CHUNKING` is used, only one `CHUNK[INT]` parameter may be included.
    1. Minimum number of elements: If provided, then this array must have at least one element in the list.
    2. Maximum number of elements: The list must contain no more than 16 elements in the list.
2. *combination* — An expression that defines how the task parameters are combined to produce the parameter space that
   maps a Step to a set of Tasks. Each Task has a single value for each task parameter that specifies its coordinates in
   the defined space. If not provided, then the default is all possible combinations of task parameter values.

#### 3.4.1. `<TaskParameterDefinition>`

Definition of a single task parameter; its name, type, and the range of values that it takes.

```bnf
<TaskParameterDefinition> ::= <IntTaskParameterDefinition> |
                              <FloatTaskParameterDefinition> |
                              <StringTaskParameterDefinition> |
                              <PathTaskParameterDefinition> |
                              <ChunkIntTaskParameterDefinition> # @extension TASK_CHUNKING
```

##### 3.4.1.1. `<IntTaskParameterDefinition>`

An integer valued task parameter. An `<IntTaskParameterDefinition>` is the object:

```yaml
name: <Identifier>
type: "INT"
range: <IntRangeList> | <IntRangeExpr>
```

With:

```bnf
<IntRangeList> ::= [ <integer> | <intstring> | <TaskParameterStringValue>, ... ]
```

Where `<intstring>` is a string whose value is the string representation of an integer value in base-10,
`<TaskParameterStringValue>` (See [&lt;TaskParameterStringValue&gt;](#342-taskparameterstringvalue)) must resolve to the
string representation of an integer value in base-10, each with optional white space around it
(see [Numeric strings](#75-numeric-strings)), and:

1. *name* — The name of the parameter.
2. *type* — The literal "INT", defining this parameter as integer valued.
3. *range* — The list of values that the parameter takes on to define Tasks of the Step.
4. `<IntRangeList>` is subject to the constraints:
   * Minimum number of elements: If provided, then this list must contain at least one element.
   * Maximum number of elements: The list must not contain more than 1024 elements.

The value of a task parameter of this type can be referenced in format strings that will be evaluated when running a Task
using the following names:

1. `Task.Param.<name>` and
2. `Task.RawParam.<name>`

###### 3.4.1.1.1. `<IntRangeExpr>`

This is a [Format String](#73-format-strings) with an expression for providing an array of integer values using a succinct
string representation. The motivating use-case for this form is providing a succinct way to describe a frame range, but
this has been generalized to apply to more than simple positive integer frame numbers.

```bnf
<IntRangeExpr> ::= <Element> | <Element>,<IntRangeExpr>
<Element>      ::= <WS>*<Int><WS>* | <WS>*<Range><WS>* | <WS>*<SkipRange><WS>*
<Range>        ::= <Int><WS>*-<WS>*<Int>
<SkipRange>    ::= <Range>:<Skip>
<Int>          ::= Any integer value (positive, negative, or zero)
<Skip>         ::= base-10 non-zero number
<WS>           ::= whitespace character: tabs or spaces
```

With:

1. `<Int>` — The specific number given
2. `<Range>` = `x-y` —  The set of values $`\{x\} \cup\{ x+m: m\in\mathbb{Z}^+, x+m\leq y\}`$
3. `<SkipRange>` = `x-y:n`— The set of values
   $`\{x\}\cup\{x+mn: m\in\mathbb{Z}^+, x+mn\leq y\textrm{ if }n>0, x+mn\geq y\textrm{ if }n<0\}`$

Subject to the constraint that no two elements of the expression overlap. The *span* of an element is the interval
from the smallest to the largest value in its set, not its written endpoints, so the span of "1-10:4" is 1 to 9 and
the span of "19-23:5" is the single value 19. Two elements overlap when their spans share at least one integer, even
when their sets share no value: "1-9:2,2-10:2" is an error, since the spans 1 to 9 and 2 to 10 intersect.

The number of values that an `<IntRangeExpr>` expands to is not constrained by this specification. In particular, the maximum of 1024 elements that §3.4.1.1 places on an `<IntRangeList>` does not apply to this form; expressing a range of more than 1024 values, such as a long frame range, is the motivating use-case for it. An implementation that needs to bound the number of Tasks a Step may define is expected to do so with its own limit on the Task count, not by constraining this expression.

The elements of the range expression are combined to form a list of values in increasing order.

The value of a range expression is this list; the way it is written, including the order of its elements, how its
values are split into elements, and white space, is not part of the value.

For example:

|`<IntRangeExpr>`|**List of values**|
|---|---|
|"1 - 5"|`[1, 2, 3, 4, 5]`|
|"1 - -1"|`[1]`|
|"-1 - 1"|`[-1,0,1]`|
|"1-5:2"|`[1,3,5]`|
|"10-15:2,1-5"|`[1,2,3,4,5,10,12,14]`|
|"1-10:4"|`[1,5,9]`|
|"1-10:4,10-15"|`[1,5,9,10,11,12,13,14,15]`|
|"1-10:4,9-15"|Error: ranges overlap|
|"1-9:2,2-10:2"|Error: ranges overlap|

**Canonical form.** Each range expression value has one *canonical form*, a string determined by its list of values
alone. Wherever this specification writes a range expression value as a string, it is written in its canonical form,
unless the specification gives that value another form (as it does for a `CONTIGUOUS` chunk; see
[&lt;ChunkIntTaskParameterDefinition&gt;](#3415-chunkinttaskparameterdefinition-extension-task_chunking)).

For a list of values $`v_1 < v_2 < \dots < v_n`$, the canonical form is built by splitting the list, from the left,
into runs:

1. A run starts at the first value not yet in a run, $`v_i`$. If $`v_i`$ is the last value, the run is $`v_i`$ alone.
2. Otherwise let $`s = v_{i+1} - v_i`$, and extend the run to the last value $`v_j`$ such that every two consecutive
   values from $`v_i`$ to $`v_j`$ differ by $`s`$.
3. If the run has three or more values ($`j \geq i + 2`$), it is $`v_i, \dots, v_j`$, and the next run starts at
   $`v_{j+1}`$. Otherwise the run is $`v_i`$ alone, and the next run starts at $`v_{i+1}`$.

Each run is written as `x` when it is the single value `x`; as `x-y` when its values are `x` to `y` with step 1; and
as `x-y:s` when they are `x` to `y` with step `s` > 1. Integers are written in base 10, with a leading `-` when
negative, and with no `+` sign and no leading zeros. The runs are joined by `,`, with no white space.

The canonical form is a valid `<IntRangeExpr>` whose list of values is the original list. Parsing it and writing the
result in canonical form again gives the same string, and two range expressions have the same canonical form exactly
when they have the same list of values.

|List of values|**Canonical form**|
|---|---|
|`[5]`|"5"|
|`[1,2]`|"1,2"|
|`[1,2,3]`|"1-3"|
|`[1,3,5,7,9]`|"1-9:2"|
|`[3,7]`|"3,7"|
|`[1,3,4,5]`|"1,3-5"|
|`[1,2,4]`|"1,2,4"|
|`[1,2,3,5,7,9]`|"1-3,5-9:2"|
|`[2,4,6,8,9,10]`|"2-8:2,9,10"|
|`[13,14,15,16,17,18,19]`|"13-19"|
|`[-3,-2,-1]`|"-3--1"|
|`[-2,-1,3,4,5,7,8,9,12,100]`|"-2,-1,3-5,7-9,12,100"|

So "1-10:4" is written "1-9:4", "5-1:-1" is written "1-5", "1,3,5,7,9" is written "1-9:2", and "19-23:5,13-18" and
"13-18,19" are both written "13-19".

A range expression can denote very many values with few elements, and an implementation should compute the canonical
form without listing the values. One way (informative): represent the value as a sequence of arithmetic progressions
in increasing order, each with a start, a positive step, and a count. Each `<Int>`, `<Range>`, or `<SkipRange>`
element of the grammar is one progression. Walk the runs as above. Extending a run along a progression whose step is
$`s`$ jumps to the end of that progression in one move, and crossing to the next progression compares its first value
with the current one. Each progression is visited a bounded number of times, so the work is proportional to the number
of progressions and never to the number of values. The canonical form has at most two runs per progression, so an
implementation that keeps a range expression as the runs of its canonical form, and builds new values from those runs,
does this work in time proportional to the number of runs. Reading an arbitrary `<IntRangeExpr>` is proportional to
its number of elements, which can exceed its number of runs: "1,2,3,4,5,6" has six elements and one run. The step of a
run of three or more values fits in a 64-bit signed integer; the difference between two consecutive values may not, so
an implementation computes $`s`$ in wider arithmetic or checks for overflow first.

##### 3.4.1.2. `<FloatTaskParameterDefinition>`

A floating point valued task parameter. An `<FloatTaskParameterDefinition>` is the object:

```yaml
name: <Identifier>
type: "FLOAT"
range: <FloatRangeList>
```

With:

```bnf
<FloatRangeList> ::= [ <float> | <floatstring> | <TaskParameterStringValue>, ... ]
```

Where `<floatstring>` is a string whose value is the string representation of a floating point value in base-10,
`<TaskParameterStringValue>` (See [&lt;TaskParameterStringValue&gt;](#342-taskparameterstringvalue)) must resolve to the
string representation of a floating point value in base-10, each with optional white space around it
(see [Numeric strings](#75-numeric-strings)), and:

1. *name* — The name of the parameter.
2. *type* — The literal "FLOAT", defining this parameter as floating point valued.
3. *range* — The list of values that the parameter takes on to define Tasks of the Step.
4. `<FloatRangeList>` is subject to the constraints:
   * Minimum number of elements: If provided, then this list must contain at least one element.
   * Maximum number of elements: The list must not contain more than 1024 elements.

The value of a task parameter of this type can be referenced in format strings that will be evaluated when running a Task
using the following names:

1. `Task.Param.<name>` and
2. `Task.RawParam.<name>`

##### 3.4.1.3. `<StringTaskParameterDefinition>`

A string valued task parameter. A `<StringTaskParameterDefinition>` is the object:

```yaml
name: <Identifier>
type: "STRING"
range: [ <TaskParameterStringValue>, ... ] # @fmtstring
```

1. *name* — The name of the parameter.
2. *type* - The literal "STRING", defining this parameter as string valued.
3. *range* — The list of values that the parameter takes on to define tasks of the step.
   See: [&lt;TaskParameterStringValue&gt;](#342-taskparameterstringvalue).
    1. Minimum list length: One element
    2. Maximum list length: 1024 elements

The value of a task parameter of this type can be referenced in format strings that will be evaluated when running a Task
using the following names:

1. `Task.Param.<name>` and
2. `Task.RawParam.<name>`

##### 3.4.1.4. `<PathTaskParameterDefinition>`

A string valued task parameter that represents an absolute path to a file or directory, and will automatically have any
defined path mapping applied to it. A `<PathTaskParameterDefinition>` is the object:

```yaml
name: <Identifier>
type: "PATH"
range: [ <TaskParameterStringValue>, ... ] # @fmtstring
```

1. *name* — The name of the parameter.
2. *type* — The literal "PATH", defining this parameter as string valued path parameter.
3. *range* — The list of values that the parameter takes on to define tasks of the step.
   See: [&lt;TaskParameterStringValue&gt;](#342-taskparameterstringvalue).
    1. Minimum list length: One element
    2. Maximum list length: 1024 elements

The value of a task parameter of this type can be referenced in format strings that will be evaluated when running a Task
using the following names:

1. `Task.Param.<name>` — the value of the parameter with relevant path mapping rules applied to it; and
2. `Task.RawParam.<name>` — the value of the parameter as it was defined, with no path mapping rules applied.

##### 3.4.1.5. `<ChunkIntTaskParameterDefinition>` `@extension TASK_CHUNKING`

An integer valued task parameter, processed as chunks instead of as individual elements.
At most one `CHUNK[INT]` parameter can be specified in a step parameter space. When forming
a chunk to run, all the non-chunked dimensions take on a single value, and the chunked dimension
takes a set of values that satisfies the range constraint. A `<ChunkIntTaskParameterDefinition>` is the object:

```yaml
  name: <Identifier>
  type: "CHUNK[INT]"
  range: <IntRangeList> | <IntRangeExpr>
  chunks:
    defaultTaskCount: <integer> | <intstring> # @fmtstring
    targetRuntimeSeconds: <integer> | <intstring> # @optional @fmtstring
    rangeConstraint: "CONTIGUOUS" | "NONCONTIGUOUS"
```

See section `<IntTaskParameterDefinition>` for the definitions of `<IntRangeExpr>` and `<intstring>`.

1. *name* — The name of the parameter.
2. *type* — The literal "CHUNK[INT]", defining this parameter as integer valued and processed
     as chunks.
3. *range* — The list of values that the parameter takes on to define Tasks of the Step.
4. *chunks* — Specifies how to form sets of values into chunks.
    1. *defaultTaskCount* — How many tasks to combine into a single chunk by default.
        1. Minimum value: 1
    2. *targetRuntimeSeconds* — If provided and its value is greater than 0, the number of seconds
        to aim for when forming chunks. A scheduler can ignore this, or dynamically adjust
        the chunk task count to be closer to this value once some chunks have completed.
        When the value is 0, a scheduler should ignore this configuration and use `defaultTaskCount`
        for each chunk.
        1. Minimum value: 0
    3. *rangeConstraint* — If CONTIGUOUS, a chunk must always be a contiguous range
        of integers, written as two integers separated by "-", `<N>-<M>`, like a single "5-5" or interval "1-10",
        even when it has one or two values. This is the only range expression value this specification does not
        write in canonical form.
        If NONCONTIGUOUS, a chunk can be an arbitrary set of integers, written in the canonical form of
        [§3.4.1.1.1](#34111-intrangeexpr) like "1,3,7,9" or "1-3,5-9:2". Frame ranges are inclusive, so "10-20"
        contains 11 frames.
5. `<IntRangeList>` is subject to the constraints:
   * Minimum number of elements: If provided, then this list must contain at least one element.
   * Maximum number of elements: The list must not contain more than 1024 elements.

The value of a task parameter of this type can be referenced in format strings that will be evaluated when running a Task
using the following names:

1. `Task.Param.<name>` and
2. `Task.RawParam.<name>`

#### 3.4.2. `<TaskParameterStringValue>`

A [Format String](#73-format-strings) subject to the following constraints:

1. Allowed characters: Any
2. Minimum length: 1 character.
3. Maximum length: 1024 characters after the format string has been resolved.

With the EXPR extension, an element of a task parameter's `range` list that is exactly `"{{<expr>}}"` is a list
item, which can resolve to no value or to several. See
[Task Parameter Range Field Extensions](2026-02-Expression-Language#1312-task-parameter-range-field-extensions).

#### 3.4.3. `<CombinationExpr>`

The combination expression defines how to combine the task parameters to define the parameter space of the Step. If not
provided then the expression defaults to the product of all defined task parameters. The string takes the form:

```bnf
<CombinationExpr> ::= <CombinationExpr> '*' <Element> | <Element>
<Element>         ::= <Associative> | <Identifier>
<Associative>     ::= '(' <ExprList> ')'
<ExprList>        ::= <ExprList>,<CombinationExpr> | <CombinationExpr>
```

Subject to the following constraints:

1. Allowed characters: Any allowed in an `<Identifier>` plus the space, `*`, `(`, and `)` characters.
2. Minimum length: 1 character.
3. Maximum length: 1280 characters.
4. Each `<Identifier>` in the expression must be the name of a defined task parameter, and each task parameter must occur
   exactly once in the entire expression.
5. Every comma-separated expression within an associative operator must have the exact same number of values defined
   in their range.
6. If a task parameter is chunked, for example it has type `CHUNK[INT]`, it must not be
   combined with any other task parameter using the associative operator. For example if
   `A` is chunked, then `A * B` is permitted but `(A, B)` is an error.

For example, given the four Task Parameters named "A", "B", "C", and "D" with values:

```python
A=[1,2,3]
B=[10,11,12]
C=[20,21]
D=["a","b","c"]
```

The following table lists some expressions and the resulting parameter space.

|**Expression**|**Parameter Space**|
|---|---|
|A * B     |(A=1,B=10), (A=1,B=11), (A=1,B=12), (A=2,B=10), (A=2,B=11), ...|
|(A,B)     |(A=1,B=10), (A=2,B=11), (A=3,B=12)|
|(A,B) * C |(A=1,B=10,C=20), (A=1,B=10,C=21), (A=2,B=11,C=20), (A=2,B=11,C=21), ...|
|(A,B,D)   |(A=1,B=10,D=a), (A=2,B-11,D=b), (A=3,B=10,D=c)|
|(A,C)     |Error: length mismatch (A and C have differing numbers of values)|
|(A,B,A)   |Error: each parameter may only appear once in the expression.|

If `A` has type `CHUNK[INT]`, the parameter space is the same as if it had type `INT`,
but each chunk provided to the `onRun` action specifies an integer range expression for
`A` instead of a single value. The scheduler might select the following chunks when
`rangeConstraint` is set to `CONTIGUOUS`:

(A="1-1", B=10), (A="2-2", B=10), (A="3-3", B=10),
(A="1-2", B=11), (A="3-3", B=11), (A="1-3", B=12)

### 3.5. `<StepScript>`

The Script of a Step defines the properties of the action that the Step runs on a Worker host.

A `<StepScript>` is the object:

```yaml
let: <LetBindings> # @optional @extension EXPR
actions: <StepActions> # @incompatible python | bash | cmd | powershell | node
embeddedFiles: [ <EmbeddedFile>, ... ] # @optional @incompatible python | bash | cmd | powershell | node
python | bash | cmd | powershell | node: <SimpleAction> # @optional @fmtstring[host] @incompatible command embeddedFiles @extension FEATURE_BUNDLE_1
```

Where:

1. *let* — An ordered list of expression bindings evaluated once per task. Bound names are available in *actions*
   and *embeddedFiles* fields, and can reference `Task.Param.*` values. See: [&lt;LetBindings&gt;](#36-letbindings).
2. *actions* — The Actions that are run by Tasks of the Step.
3. *embeddedFiles* — Files embedded into the Step that are materialized to a Session's working directory as the Step's
   Task is running within the Session. See: [&lt;EmbeddedFile&gt;](#6-embeddedfile).
   1. Minimum number of items: If defined, then there must be at least one element in this list.
   2. Maximum number of items: There is no limit on the number of elements in this list.
4. *bash | cmd | node | powershell | python* - Syntactic sugar for scripts,
   removes some commonly needed boilerplate for the given script interpreter.

The format string scopes available to format strings within a `<StepScript>` are:

1. `Param.*` and `RawParam.*` — Values of Job Parameters.
2. `Session.*` — Values such as the Session's working directory.
3. `Task.*` — Values of embedded file locations defined within the `<StepScript>`, and Task Parameters.
4. Names bound by `let` in the enclosing `<StepTemplate>` and `<StepScript>`. Available with the `EXPR` extension.

#### 3.5.1. `<StepActions>`

The Actions of a Step are the set of commands that are run by the Worker Agent to accomplish the goal(s) of the Step.

```yaml
onRun: <Action>
```

Where:

1. *onRun* — The action that is run when a Task for the Step is run on a host. See: [&lt;Action&gt;](#5-action).

### 3.6. `<LetBindings>`

Available when using the `EXPR` extension.

A `<LetBindings>` is an ordered array of `<LetBinding>` strings:

```yaml
let:
  - <LetBinding>
  - <LetBinding>
  ...
```

Bindings are evaluated in declaration order. Later bindings can reference names from earlier bindings in the same
`let` block. A binding that shadows a previous binding in the same `let` block or any enclosing scope is an error.
For example, a `let` binding in a `<StepScript>` cannot shadow a binding from the enclosing `<StepTemplate>`'s `let`
block, and a `let` binding in a `<StepTemplate>`'s *stepEnvironments* cannot shadow a binding from that step's `let` block.

Constraints:
1. Minimum number of items: If defined, then there must be at least one element in this list.
2. Maximum number of items: 50.

#### 3.6.1. `<LetBinding>`

A `<LetBinding>` is a string containing a Python assignment expression:

```bnf
<LetBinding>     ::= <UserIdentifier><WS>*"="<WS>*<Expression>
<UserIdentifier> ::= [a-z_][A-Za-z0-9_]*
<Expression>     ::= (any valid expression as defined by the EXPR extension)
<WS>             ::= whitespace character: tabs or spaces
```

Where:

1. The `<UserIdentifier>` must start with a lowercase letter or underscore. This ensures user-defined names never
   conflict with spec-defined symbols (`Param`, `Task`, `Session`, `Env`, `RawParam`), which always start with an
   uppercase letter.
2. Minimum length of `<UserIdentifier>`: 1 character.
3. Maximum length of `<UserIdentifier>`: 512 characters.
4. The `<Expression>` is evaluated according to the rules defined by the `EXPR` extension. See:
   [Expression Language Specification](2026-02-Expression-Language).
5. The type of the binding is the natural result type of the expression.

Examples:

```yaml
let:
  - frame_count = Param.EndFrame - Param.StartFrame + 1
  - output_dir = Param.OutputRoot / Param.ProjectName
  - files = [Param.InputDir / f for f in Param.FileNames]
```

#### 3.6.2. Let Binding Scope Summary

The following table summarizes where `let` bindings can appear, what symbols they can reference,
and where the bound names are available:

| Location | Can Reference | Bound Names Available In |
|----------|---------------|--------------------------|
| `<StepTemplate>.let` | `Param.*`, `RawParam.*`, `Job.Name`, `Step.Name`, earlier bindings in same `let`, and with `ENV_PARAMS` `Job.EnvNames` | *stepEnvironments*, *hostRequirements*, *parameterSpace*, *script* (including nested `<StepScript>.let` or `<SimpleAction>.let`), and with `ENV_PARAMS` the *parameters* values and *enableIf* of *dependencies* entries |
| `<StepScript>.let` | `Param.*`, `RawParam.*`, `Task.Param.*`, `Task.RawParam.*`, `Session.*`, `Task.File.*`, `Job.Name`, `Step.Name`, step-level bindings, earlier bindings in same `let`, in-scope `Service.<name>.<port>.*` (`SERVICE` extension) | *actions*, *embeddedFiles* |
| `<SimpleAction>.let` | `Param.*`, `RawParam.*`, `Task.Param.*`, `Task.RawParam.*`, `Session.*`, `Job.Name`, `Step.Name`, step-level bindings, earlier bindings in same `let`, in-scope `Service.<name>.<port>.*` (`SERVICE` extension) | *script*, *args* |
| `<EnvironmentScript>.let` | `Param.*`, `RawParam.*`, `Session.*`, `Env.File.*`, `Job.Name`, earlier bindings in same `let`, with `ENV_PARAMS` `Job.EnvNames` and the enclosing Environment's `Env.Param.*` and `Env.RawParam.*`, and in-scope `Service.<name>.<port>.*` for the Services the Environment lists or, for a Step Environment, that its Step lists (`SERVICE` extension) | *actions*, *embeddedFiles* |
| `<Service>.let` (`SERVICE` extension) | `Param.*`, `RawParam.*`, `Job.Name`, `Job.EnvNames`, earlier bindings in same `let` | *hostRequirements*, *variables*, *script* (including nested `<ServiceScript>.let`), the numeric `@fmtstring` fields of *ports*, *healthCheck*, and *restartPolicy*, the *parameters* values and *enableIf* of *dependencies* entries |
| `<ServiceScript>.let` (`SERVICE` extension) | `Param.*`, `RawParam.*`, `Session.*`, `Service.File.*`, in-scope `Service.<name>.<port>.*`, `Job.Name`, `Job.EnvNames`, service-level bindings, earlier bindings in same `let` | *actions*, *embeddedFiles* |

Note: `Task.Param.*` and `Task.RawParam.*` are only available in `<StepScript>` and `<SimpleAction>` contexts because task parameter
values are not known until task execution time.

Note: `Task.File.*` symbols in `<StepScript>.let` and `Env.File.*` symbols in `<EnvironmentScript>.let` refer to
embedded files defined in the same script. The file path is determined before evaluation, so `let` bindings can
reference the path where the file will be written, even though the file content (which may also contain format
strings) is evaluated separately.

Note: `Job.Name` is concrete at job creation, so it is available in every `let` scope. `Step.Name` is scoped to the
Step Template (see [7.3.1](#731-value-references)), so it is available in the Step-side `let` scopes but not in
`<EnvironmentScript>.let`, which may also appear in a Job-level environment or a standalone environment template where
no enclosing Step exists.

## 4. `<Environment>`

The Environment is a mechanism provided in this specification to enable users to amortize expensive, or time-consuming,
setup and tear-down operations of the worker host's environment over a sequence of Tasks run back-to-back on the worker.
Each Environment defines actions to run on a host when entering or exiting the Environment.

An `<Environment>` is the object:

```yaml
name: <EnvironmentName>
description: <Description> # @optional
envParameterDefinitions: [ <EnvironmentParameterDefinition>, ... ] # @optional @extension ENV_PARAMS
activation: <EnvironmentActivation> # @optional @extension ENV_PARAMS
hostRequirements: <HostRequirements> # @optional @extension ENV_PARAMS
enableIf: <Expression> # @optional @expr bool @extension ENV_PARAMS
exclusiveGroup: <Identifier> # @optional @extension ENV_PARAMS
dependencies: [ <StepDependency>, ... ] # @optional @extension SERVICE
script: <EnvironmentScript> # @optional
variables: <EnvironmentVariables> # @optional
```

Where:

1. *name* — An identifier given to the environment that is unique within the Environment's defined scope: the Job
   Template for a Job Environment, and the Step Template for a Step Environment.
2. *description* — A description to apply to the environment. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *envParameterDefinitions* — The parameters that a Step whose Sessions enter this Environment may supply values for,
   through an *environment* entry in its *dependencies* (see [&lt;StepDependency&gt;](#32-stepdependency)). Their
   values are available within this Environment as `Env.Param.<name>` and `Env.RawParam.<name>`.
   See: [&lt;EnvironmentParameterDefinition&gt;](#45-environmentparameterdefinition-extension-env_params). Available
   with the `ENV_PARAMS` extension. Constraints:
    1. Minimum number of elements: If provided, then this list must contain at least one element.
    2. Maximum number of elements: 50, also with the `FEATURE_BUNDLE_1` extension, which raises the limit on
       *parameterDefinitions* but not this one.
    3. No two definitions in this list may have the same value for the `name` property. A name may coincide with a Job
       Parameter name or with a parameter of another Environment; they do not conflict.
4. *activation* — Which Sessions of the Job enter this Environment. `<EnvironmentActivation>` is one of:
    * `ALWAYS` — Every Session of the Job enters this Environment, in its position in the Job's Environment order
      ([§1.1](#11-job-template) *jobEnvironments*). No Step can leave it out. A Step's disabled *environment* entry for
      it is an error, and so is its *enableIf* being `false` for a Step. Either error names the Step and the
      Environment. Where the Environment's *enableIf*, or, for a Job Environment, the *enableIf* of a Step's
      *environment* entry that names it, is known at template validation to be `false`, the error is reported there
      ([§7.4](#74-template-processing-stages), [§7.6](#76-expression-fields) rule 5). Otherwise it is reported when the
      Job is created, or earlier as §7.6 rule 6 says. For a disabled entry, template validation of the Job Template
      alone reports it only for an entry that names a *jobEnvironments* entry. A validator that is given the Environment
      Templates to be attached reports it for other entries as §7.4 and §7.6 rule 6 say. A `true` *enableIf* is not an
      error.
    * `BY_DEFAULT` — Every Session of the Job enters this Environment, in its position in the Job's Environment order,
      except the Sessions of a Step that declines it with a disabled *environment* entry, and of a Step for which its
      *enableIf* is `false`. This is the default in a document that lists `ENV_PARAMS`: a *jobEnvironments* entry of
      such a Job Template, or the *environment* of such an Environment Template, that omits *activation* has
      `BY_DEFAULT`.
    * `ON_REQUEST` — Only the Sessions of a Step that requests this Environment, through an enabled *environment* entry
      in its *dependencies*, enter it, less any Step for which its *enableIf* is `false`.

   A Step Environment has no *activation* (it is not permitted on a *stepEnvironments* entry), and this default does
   not apply to it. Only the Sessions of its own Step enter it, and they do not if its *enableIf* is `false` for that
   Step.

   The *environment* of an Environment Template that does not list `ENV_PARAMS`, attached to a Job Template that does,
   is an *Environment without `ENV_PARAMS` active*. It behaves as one with `activation: ALWAYS` and no *enableIf*: every
   Session of the Job enters it, and it applies to every Step ([&lt;StepDependency&gt;](#32-stepdependency) constraint
   7). Unlike for an `ALWAYS` Environment, a Step's disabled *environment* entry for it has no effect and is not an
   error (see [&lt;StepDependency&gt;](#32-stepdependency) *enableIf*). It declares no *envParameterDefinitions*, since
   that field needs the extension. So a Job Template that lists `ENV_PARAMS` cannot leave out an Environment written
   before the extension, such as one that a render management system attaches to every Job for licensing or auditing.
   An entry that names it without *parameters* is valid, and an enabled one that supplies *parameters* to it is an error
   ([&lt;StepDependency&gt;](#32-stepdependency) constraint 5). In a Job Template that does not list `ENV_PARAMS`, no
   Step has an *environment* entry, and neither its Job Environments nor an attached Environment from an Environment
   Template that does not list `ENV_PARAMS` can have an *activation* or an *enableIf*, so every Session of the Job
   enters each of them, as without the extension. Each of them applies to every Step and, when Job creation takes the
   steps of [§7.4.1](#741-job-creation-with-env_params), is in every Step's set (step 4). No other rule is needed for
   them.

   A Session that does not enter an Environment does not enter or exit it, does not have its *variables* set, and does
   not have it in its Environment stack. The Environments a Session does enter keep their relative order. An Environment
   whose *activation* is `ALWAYS` is entered by every Step's Sessions, or the Job is rejected. An Environment without
   `ENV_PARAMS` active is entered by every Step's Sessions, and so, in a Job Template that does not list `ENV_PARAMS`,
   are its Job Environments and every attached Environment from an Environment Template that does not list `ENV_PARAMS`.
   So a check that depends on whether a Step's Sessions enter any of these may treat each of them as entered. Doing so
   cannot make the check fail for inputs with which Job creation would succeed, since a Step's Sessions always enter
   them, or the Job is rejected. Whether such a check's error is reported before the Job is created is decided by
   [§7.4](#74-template-processing-stages) and [§7.6](#76-expression-fields) rule 6. Such rules include the
   `WRAP_ACTIONS` single-layer rule and the [Combined Host Requirements](#333-combined-host-requirements).
   Available with the `ENV_PARAMS` extension.
   Constraints:
    1. An implementation must reject an `<EnvironmentActivation>` it does not recognize. The values are case-sensitive,
       as are this schema's other enumerated values except parameter type names. `always` and `On_Request` are not
       recognized.
5. *hostRequirements* — Requirements on the Worker Host that every Session entering this Environment must satisfy, in
   addition to those of the Step whose Sessions they are. The object is a
   [&lt;HostRequirements&gt;](#33-hostrequirements) with the same shape and constraints as on a `<StepTemplate>`,
   including the `ENV_PARAMS` rules for empty and discarded requirements. Its format strings may reference only the
   values that the [`ENV_PARAMS` Scope Summary](#732-env_params-scope-summary) gives. They are resolved when the Job is
   created, once for each Step whose Sessions enter the Environment, with that Step's effective values (see
   [§3.2.2](#322-effective-environment-parameter-values)). So one Environment may impose different requirements on
   different Steps. They are also resolved, only so that an error in them is reported, for each Step for which the
   Environment is superseded and its *enableIf* is not `false` for the Step (see *exclusiveGroup*), and, if they are
   resolved for no Step, whatever the reason, once for the Job, with the values that *enableIf* below says. An error
   that the evaluation for the Job finds is reported only where it holds whatever the unresolved values are. Neither
   result is combined with any Step's requirements ([Combined Host Requirements](#333-combined-host-requirements)). How
   the requirements combine with the Step's is specified in
   [Combined Host Requirements](#333-combined-host-requirements). Available with the `ENV_PARAMS` extension.
6. *enableIf* — Whether a Step's Sessions enter this Environment. An [expression field](#76-expression-fields) of type
   `bool`. The values it may reference are given in the [`ENV_PARAMS` Scope Summary](#732-env_params-scope-summary). It
   is evaluated when the Job is created, once for each Step that the Environment applies to, with that Step's effective
   values, which are concrete then (see [§3.2.2](#322-effective-environment-parameter-values) item 2), except for a
   Step for which the Environment is superseded (see *exclusiveGroup*). The Steps it applies to are given by its
   *activation* and the Steps' *environment* entries ([&lt;StepDependency&gt;](#32-stepdependency) constraint 7), or,
   for a Step Environment, its own Step. Each such Step must supply the Environment's parameters that have no
   `default`, as constraint 7 says. A `null` result is an error. If omitted, the Environment is enabled for every such
   Step. Where it is `false` for a Step, that Step's Sessions do not enter the Environment (see *activation*).

   If it is evaluated for no Step, whatever the reason, it is evaluated once for the Job, so that an error in it is
   reported although no Step's Sessions enter the Environment. Examples are an `ON_REQUEST` Environment that no Step
   requests, and a `BY_DEFAULT` one that every Step declines or that applies to no Step. For this evaluation, each
   `Env.Param.<name>` and `Env.RawParam.<name>` is `unresolved[T]` of its parameter's type, whether or not the parameter
   has a `default`. For a Step Environment, the Step's `let` bindings are `unresolved[T]` of their types too, whether or
   not they were computed, and `Step.Name` is its Step's name. Job Parameters and `Job.*` values are concrete. An error
   is reported only where it holds whatever the unresolved values are, as at template validation
   ([§7.6](#76-expression-fields) rule 5). So `1 / 0`, a name that does not exist, and `Param.X // Param.Y` with `Y`
   submitted as `0` are errors, and `10 // Env.Param.N` is not. The result is then discarded, and the Environment is not
   entered. Where the Job is already rejected for a value that the *enableIf* reads, which errors are reported is as
   [§3.2.2](#322-effective-environment-parameter-values) item 2 says. Available with the `ENV_PARAMS` extension.
7. *exclusiveGroup* — A name shared by Environments of which a Step's Sessions enter at most one, such as Environments
   that each provide software in a different way. See: [&lt;Identifier&gt;](#71-identifier). For each Step, of the
   Environments its Sessions would otherwise enter that have the same *exclusiveGroup* and are not disabled by their
   *enableIf*, only the first in the Job's Environment order ([§1.1](#11-job-template) *jobEnvironments*) is entered.
   They are taken in that order, and once one is entered, the later ones are *superseded* for the Step: its Sessions do
   not enter them, and they are disabled for it (see [§3.2.2](#322-effective-environment-parameter-values)). The
   *enableIf* of each later one is still evaluated for the Step, with the Step's effective values, so that an error in
   it is reported, and the Environment is superseded whatever the result. A superseded Environment's values are not
   checked, so a value that fails to resolve or does not convert is not an error: the *enableIf* reads it as
   `unresolved[T]` of its parameter's type, and an error that depends on it is not reported. A missing value is still an
   error under constraint 7 ([§3.2.2](#322-effective-environment-parameter-values) item 2). Unless the *enableIf* is
   `false` for the Step, which an unresolved result is not, the Environment's *hostRequirements* are resolved for the
   Step in the same way, and an error in them is reported, but they are not combined with the Step's requirements.
   Attached Environments come first in the Job's Environment order, so an attached Environment can supersede one of the
   Job Template's *jobEnvironments*. The order in which Environments are attached decides which of them a Step uses, and
   a Step for which the first is disabled uses the next. Available with the `ENV_PARAMS` extension. Constraints:
    1. An Environment whose *activation* is `ALWAYS` must not have an *exclusiveGroup*.
8. *dependencies* — The Services this Environment depends on, each a [&lt;StepDependency&gt;](#32-stepdependency) with
   the `service` key. Available only when using the `SERVICE` extension. An Environment lists the Services whose clients
   it configures, and listing one makes its endpoint visible to the Environment. Every entity whose Sessions enter the
   Environment depends on each Service it lists: a Step is in the Service's scope ([Service scope](#91-service-scope)
   rule 3), and a Service gains an edge to each listed Service in the dependency graph
   ([&lt;StepDependency&gt;](#32-stepdependency) constraint 12), so it starts only once the listed Service is READY. A
   Service's Sessions choose the Environments they enter exactly as a Step's do, by the rules of this section and the
   Service's own *environment* entries, among the Environments of the Service's own document and of the Environment
   Templates attached before it (see [How Jobs Are Run](How-Jobs-Are-Run#services)). For a Service of an Environment
   Template, the Environments of a later document are not among them: the rules that say every Session of the Job enters
   an Environment, such as *activation* `ALWAYS`, and the rules that decide which Environments apply to a Step, such as
   [&lt;StepDependency&gt;](#32-stepdependency) constraint 7 and [§7.4.1](#741-job-creation-with-env_params) step 4,
   cover only these Environments for the Service, and its Sessions not entering a later document's Environment is not an
   error. There is no exception for an Environment that lists the Service: a Service whose Sessions would enter such an
   Environment is a cycle and is rejected. The template author keeps the Service out, for example with an
   `activation: ON_REQUEST` client Environment that the Steps request, or with a disabled *environment* entry on the
   Service that declines a `BY_DEFAULT` one. Constraints:
      1. Minimum number of elements: If provided, then this list must contain at least one element.
      2. Every entry must use the `service` key and name a Service of the same document's `services` or, in a Job
         Template, of its `externalServices`. An Environment is entered by the Sessions of many Steps and Services, so a
         Step entry would order all of them after that Step; each orders itself with its own `dependencies` instead.
      3. No two entries may name the same Service.
      4. Not permitted on a `stepEnvironments` entry, which follows its Step's *dependencies*.
9. *script* — The action that is taken by this Environment when it is run on a Worker host.
10. *variables* — A set of environment variable name/value pairs, with the values being
   [Format Strings](#73-format-strings) that are resolved when entering the environment. The specified variables must be
   set prior to running either `onEnter` or `onExit` for the environment, and for all actions that are run with the
   environment active.
11. At least one of "script" or "variables" must be provided.

*envParameterDefinitions*, *activation*, *hostRequirements*, and *exclusiveGroup* are permitted on a Job Template's
*jobEnvironments* entries and on an Environment Template's *environment*. They are not permitted on a
*stepEnvironments* entry.

A check that depends on which Environments a Step's Sessions enter, such as the `WRAP_ACTIONS` single-layer rule
([&lt;EnvironmentActions&gt;](#43-environmentactions) constraint 2), uses what is known at each stage (see
[§7.4](#74-template-processing-stages) and [§7.6](#76-expression-fields) rules 5 and 6). Before the Job is created:

* A Step's Sessions may be taken to enter every Environment whose *activation* is `ALWAYS`, every Environment without
  `ENV_PARAMS` active, and, in a Job Template that does not list `ENV_PARAMS`, its Job Environments and every attached
  Environment from an Environment Template that does not list `ENV_PARAMS` ([&lt;Environment&gt;](#4-environment)
  *activation*).
* They are known to enter an Environment whose *enableIf* is absent or known to be `true` when the Step would otherwise
  enter it: by `activation: BY_DEFAULT` with no entry for it or with an entry whose *enableIf* is absent or known to be
  `true`, or through such an entry.
* They are known not to enter one whose *enableIf* is known to be `false`, nor a `BY_DEFAULT` or `ON_REQUEST` one for
  which the Step's entry has an *enableIf* known to be `false`.
* An Environment with an *exclusiveGroup* is known to be entered only when, in addition, every Environment of the Job
  before it in its group is known not to be entered. The Environment Templates to be attached come before the Job
  Template's own Environments, so for a validator that is not given them a Job Environment with an *exclusiveGroup* is
  never known to be entered. An Environment with an *exclusiveGroup* is known not to be
  entered when one before it in its group would, by the bullets above, be known to be entered.
* Whether a Step's Sessions enter any other Environment is not known before the Job is created.

Here an *enableIf* is known to be `true` or `false` as [§7.6](#76-expression-fields) rule 5 says, and an Environment
taken to be entered by the first bullet counts as known to be entered only when its *enableIf* is absent or known to be
`true`. For example, two wrapping Environments known to be entered violate the single-layer rule whatever a third does,
so §7.6 rule 6 says the error should be reported before the Job is created. Constraint 7 does not use these bullets
([&lt;StepDependency&gt;](#32-stepdependency) constraint 7).

The format string scopes available to format strings within an Environment are:

1. `Param.*` and `RawParam.*` — Values of Job Parameters.
2. `Session.*` — Values such as the Session's working directory.
3. `Env.*` — Scope of the environment entity itself. Values such as the embedded files defined within the Environment
   entity. With the `ENV_PARAMS` extension, also `Env.Param.*` and `Env.RawParam.*`, the values of this Environment's
   parameters with which the Session entered it (see [§7.3.1](#731-value-references)), except in an Action's *timeout*
   and *cancelation*, which are resolved when the Job is created. A Step's own script cannot reference `Env.Param.*`,
   and no Environment can reference another Environment's parameters.
4. Names bound by `let` in the enclosing `<EnvironmentScript>`. Available with the `EXPR` extension.
5. `Service.<name>.<port>.port` and `Service.<name>.<port>.connectAddress` — Available for a Service that the
   Environment lists in its *dependencies* (a Job Environment or an Environment Template's Environment) or, for a Step
   Environment, that its Step lists in *dependencies*; see [Section 9](#9-service-extension-service) and
   [Service scope](#91-service-scope). Available with the `SERVICE` extension.
6. `WrappedAction.*` — Available within the wrap hooks only (`onWrapEnvEnter`, `onWrapTaskRun`, `onWrapEnvExit`, and,
   with the `SERVICE` extension, `onWrapServiceEnter`, `onWrapServiceRun`, `onWrapServiceHealthCheck`, and
   `onWrapServiceExit`). Carries the wrapped `<Action>`'s fields. Available with the `WRAP_ACTIONS` extension.
   See [Wrap hook template variables](#431-wrap-hook-template-variables) for the available fields. "Within a hook"
   means throughout the hook's `<Action>`: its *command* and *args*, and its *timeout* and *cancelation* fields, which
   resolve at run time with these variables in scope. The same holds for `WrappedEnv.*`, `WrappedStep.*`, and
   `WrappedService.*` below.
7. `WrappedEnv.Name` — Available within `onWrapEnvEnter` and `onWrapEnvExit` only. The name of the inner
   environment whose action is being wrapped. Available with the `WRAP_ACTIONS` extension.
8. `WrappedStep.Name` — Available within `onWrapTaskRun` only. The name of the step whose task is being
   wrapped. Available with the `WRAP_ACTIONS` extension.
9. `WrappedService.*` — Available within the four `onWrapService*` hooks only. The name of the Service whose action is
   being wrapped and its port names, port numbers, bind addresses, and protocols. Available with the `WRAP_ACTIONS` and
   `SERVICE` extensions. See [Wrap hook template variables](#431-wrap-hook-template-variables).

Templates must not reference `WrappedAction.*` outside the wrap hooks, `WrappedEnv.*` outside `onWrapEnvEnter` and
`onWrapEnvExit`, `WrappedStep.*` outside `onWrapTaskRun`, or `WrappedService.*` outside the `onWrapService*` hooks.
Schedulers must reject templates that violate this scope rule.

Implementations of this specfication must watch STDOUT when running the `onEnter` action for any line matching:

1. The regular expression `^openjd_env: (.*)$`. The captured value must be of the form `<varname>=<value>` where
   `varname` is the name of an environment variable, and `value` is the value to assign to it. The defined value of the
   given variable will be set for all actions that are run with the environment active.
2. The regular expression `^openjd_redacted_env: (.*)$`. The captured value must be interpreted identically to
   openjd_env, and `<value>` shall be redacted with a fixed length string for this and any future occurrences from the
   emitted STDOUT message. Requires the REDACTED_ENV_VARS extension, however supporting applications must honor the
   redaction even when the extension is not specified.
3. The regular expression `^openjd_unset_env: (.*)$`. The captured value must be of the form `<varname>` where
   `varname` is the name of an environment variable. The given environment variable will be unset as long as this
   environment is active. If an environment both sets and unsets a particular environment variable, then the unset takes
   precedence.

### 4.1. `<EnvironmentName>`

A string value subject to the following constraints:

1. Allowable characters: Any unicode character except those in the Cc unicode character category.
2. Minimum length: 1 characters.
3. Maximum length: 64 characters. 512 characters if using the
`FEATURE_BUNDLE_1` extension.

### 4.2. `<EnvironmentScript>`

An `<EnvironmentScript>` is the object:

```yaml
let: <LetBindings> # @optional @extension EXPR
actions: <EnvironmentActions>
embeddedFiles: [ <EmbeddedFile>, ... ] # @optional
```

1. *let* — An ordered list of expression bindings evaluated once when the environment is entered. Bound names are
   available in *actions* and *embeddedFiles* fields. See: [&lt;LetBindings&gt;](#36-letbindings).
2. *actions* — The actions to run at different stages of the Environment's lifecycle.
3. *embeddedFiles* — Files embedded into the Environment that are materialized to a Session's working directory as the
   Environment is running within the Session. See: [&lt;EmbeddedFile&gt;](#6-embeddedfile).
   1. Minimum number of items: If defined, then there must be at least one element in this list.
   2. Maximum number of items: There is no limit on the number of elements in this list.

### 4.3. `<EnvironmentActions>`

An `<EnvironmentActions>` is the object:

```yaml
onEnter: <Action> # @optional
onWrapEnvEnter: <Action>    # @optional @extension WRAP_ACTIONS
onWrapTaskRun: <Action>     # @optional @extension WRAP_ACTIONS
onWrapEnvExit: <Action>     # @optional @extension WRAP_ACTIONS
onWrapServiceEnter: <Action>       # @optional @extension WRAP_ACTIONS SERVICE
onWrapServiceRun: <Action>         # @optional @extension WRAP_ACTIONS SERVICE
onWrapServiceHealthCheck: <Action> # @optional @extension WRAP_ACTIONS SERVICE
onWrapServiceExit: <Action>        # @optional @extension WRAP_ACTIONS SERVICE
onExit: <Action> # @optional
```

1. *onEnter* — The action run when the environment is being entered on a host.
2. *onWrapEnvEnter* — When provided, runs instead of the `onEnter` action of every *inner* environment that
   enters the session while this environment is active. Available only when using the `WRAP_ACTIONS`
   extension.
3. *onWrapTaskRun* — When provided, runs instead of the task's `onRun` action for every task that runs
   while this environment is active. Available only when using the `WRAP_ACTIONS` extension.
4. *onWrapEnvExit* — When provided, runs instead of the `onExit` action of every *inner* environment that
   exits while this environment is active. Available only when using the `WRAP_ACTIONS` extension.
5. *onWrapServiceEnter*, *onWrapServiceRun*, *onWrapServiceHealthCheck*, *onWrapServiceExit* — When this
   environment is the wrapping environment of a Service Session, these run instead of the Service's `onEnter`,
   `onRun`, `onHealthCheck`, and `onExit` respectively, exactly as `onWrapTaskRun` runs instead of a task's `onRun`.
   Available only when using both the `WRAP_ACTIONS` and `SERVICE` extensions. See
   [Wrap hook template variables](#431-wrap-hook-template-variables) and
   [&lt;ServiceActions&gt;](#97-serviceactions).
6. *onExit* — The action run when the environment is being exited on a host.

   > **NOTE:** When *onExit* action does not define a *timeout* the action will default to 300
   seconds, or five minutes. Job schedulers may provide the ability to cancel jobs/steps/tasks. A
   reasonable default expectation should be that OpenJobDescription sessions are able to end and
   cleanup within a bound amount of time.

Subject to the constraint that at least one of *onEnter* or *onExit* must be provided. (With the `WRAP_ACTIONS`
extension, an environment that defines at least one wrap hook, and every hook that the `WRAP_ACTIONS` constraints below
require of it, also satisfies this requirement.)

> **`WRAP_ACTIONS` extension constraints.**
>
> 1. *All-or-nothing rule.* An environment that defines any of `onWrapEnvEnter`, `onWrapTaskRun`, or
>    `onWrapEnvExit` must define all three. Schedulers must reject templates that define only a subset of
>    the wrap hooks before the session begins.
> 2. *Single-layer rule.* A session must contain at most one environment that defines wrap hooks.
>    Schedulers must reject sessions whose stack contains two or more such environments before
>    entering any environment.
> 3. *EXPR prerequisite.* A template that lists `WRAP_ACTIONS` in `extensions:` must also list `EXPR`.
>    Schedulers must reject templates that list `WRAP_ACTIONS` without also listing `EXPR`.
> 4. The wrapping environment's own `onEnter` and `onExit` are never wrapped; they always run
>    normally.
> 5. *Nothing-to-replace rule.* A wrap hook runs only in place of an action the inner entity
>    defines. When an inner environment defines no `onExit` — or defines no `script` at all (a
>    `variables:`-only environment) — there is nothing to replace, and the corresponding wrap
>    hook must not run for that environment. Every `<StepScript>` defines `onRun`, so
>    `onWrapTaskRun` runs for every task.
> 6. *Every action that runs inside a wrapping environment is wrapped by it* (`SERVICE` extension). When
>    `SERVICE` is declared, this rule replaces rule 1. An action runs inside a wrapping environment (one that
>    defines any wrap hook) when it runs in a session that has entered the environment and not yet exited it.
>    Each kind of action has one wrap hook:
>
>    | Action | Wrap hook |
>    |--------|-----------|
>    | An inner environment's `onEnter` | `onWrapEnvEnter` |
>    | A task's `onRun` | `onWrapTaskRun` |
>    | An inner environment's `onExit` | `onWrapEnvExit` |
>    | A Service's `onEnter` | `onWrapServiceEnter` |
>    | A Service's `onRun` | `onWrapServiceRun` |
>    | A Service's `onHealthCheck` | `onWrapServiceHealthCheck` |
>    | A Service's `onExit` | `onWrapServiceExit` |
>
>    A wrapping environment must define the hook for every kind of action that a kind of session entering it
>    may run inside it: `onWrapEnvEnter`, `onWrapTaskRun`, and `onWrapEnvExit` if any task session enters it,
>    and `onWrapEnvEnter`, `onWrapEnvExit`, and the four `onWrapService*` hooks if any Service Session enters
>    it. The check is over the actions a kind of session may run, not the actions a particular template
>    defines. A hook for a kind of action that never runs inside the wrapper is permitted and wraps nothing,
>    so a wrapper that defines all seven hooks may be attached to any queue. A future extension that adds a kind of
>    action adds its hook to the table. A wrapping environment in a
>    Step's `stepEnvironments` is entered only by task sessions, and so needs the three hooks of rule 1. Which
>    Service Sessions enter a Job Environment is stated in [&lt;Environment&gt;](#4-environment) item 8. The
>    check uses what is known at each stage: it is reported at template validation when the wrapper is in a Job
>    Template and an entity of the offending kind is known then to enter it, and is otherwise made when the Job
>    is created, naming the environment and the kind of session. A wrapped Service `onEnter`'s `openjd_env` messages
>    and a wrapped `onRun`'s `openjd_service_ready` line are recognized on the wrap script's stdout, as for every
>    `openjd_*` message under `WRAP_ACTIONS`. A wrapped `onRun`'s process is the `onWrapServiceRun` script's process,
>    so `onRun` exits when the wrap script exits ([How Jobs Are Run](How-Jobs-Are-Run#service-lifecycle), constraint
>    10). A wrap script should therefore exit when the wrapped process exits, not when its output closes, and one that
>    runs the service in a container or on another host should exit when the service exits and stop the service when
>    it is itself canceled, as [&lt;ServiceActions&gt;](#97-serviceactions) says of *onRun*; that needs the hook's own
>    cancelation to be `NOTIFY_THEN_TERMINATE`, whatever the wrapped *onRun* declares. A failed `onWrapService*` hook
>    has the effect the wrapped action's failure would have, an `onWrapServiceHealthCheck` invocation's exit status
>    being one probe result (see [&lt;ServiceHealthCheck&gt;](#94-servicehealthcheck)). For a wrapping environment
>    attached from an Environment Template, this check is made when the Job is created, from the combined Job, and
>    [Services from Environment Templates](#122-services-from-environment-templates) item 4 adds the check of the
>    `onWrapService*` hooks, including for a wrapper from a document that does not declare `SERVICE`.

#### 4.3.1. Wrap hook template variables

Each wrap hook receives the wrapped `<Action>`'s fields as read-only template variables supplied by the
runtime. The variables have identical names and semantics across all hooks, so helper scripts can
be reused unchanged.

**Available in every wrap hook (`onWrapEnvEnter`, `onWrapTaskRun`, `onWrapEnvExit`, and, with the `SERVICE` extension,
the four `onWrapService*` hooks):**

| Variable                          | Type           | Description |
|-----------------------------------|----------------|-------------|
| `WrappedAction.Command`           | `string`       | The `command` from the wrapped action. |
| `WrappedAction.Args`              | `list[string]` | The `args` from the wrapped action. |
| `WrappedAction.Environment`       | `list[string]` | Environment variables defined earlier in the session — `openjd_env` exports and environments' declarative `variables:` maps, and in the `onWrapService*` hooks the Service's own *variables* too — as `["KEY=value", ...]`. |
| `WrappedAction.Timeout`           | `int?`         | The timeout in seconds specified on the wrapped action. `null` when the wrapped action specifies no timeout. See the *timeout* defaults table in [&lt;Action&gt;](#5-action). |
| `WrappedAction.Cancelation.Mode`  | `string?`      | The cancelation method of the wrapped action (`TERMINATE` or `NOTIFY_THEN_TERMINATE`). `null` when the wrapped action defines no [&lt;CancelationMethod&gt;](#53-cancelationmethod). |
| `WrappedAction.Cancelation.NotifyPeriodInSeconds` | `int?` | The effective `notifyPeriodInSeconds` of the wrapped action when its cancelation mode is `NOTIFY_THEN_TERMINATE`, with the [&lt;CancelationMethodNotifyThenTerminate&gt;](#532-cancelationmethodnotifythenterminate) defaults applied when the wrapped action omits the field. `null` when the mode is `TERMINATE` or the wrapped action defines no `<Cancelation>`. |

**Additionally available in `onWrapEnvEnter` and `onWrapEnvExit`:**

| Variable          | Type     | Description |
|-------------------|----------|-------------|
| `WrappedEnv.Name` | `string` | The `name` of the inner environment whose action is being wrapped. |

**Additionally available in `onWrapTaskRun`:**

| Variable           | Type     | Description |
|--------------------|----------|-------------|
| `WrappedStep.Name` | `string` | The `name` of the step whose task is being wrapped. |

**Additionally available in the four `onWrapService*` hooks** (`SERVICE` extension):

| Variable                       | Type           | Description |
|--------------------------------|----------------|-------------|
| `WrappedService.Name`          | `string`       | The `name` of the Service whose action is being wrapped. |
| `WrappedService.PortNames`     | `list[string]` | The `name` of each of the Service's ports, in declaration order. |
| `WrappedService.Ports`         | `list[int]`    | The allocated port number of each port, in the same order. |
| `WrappedService.BindAddresses` | `list[string]` | The `bindAddress` of each port, in the same order. |
| `WrappedService.Protocols`     | `list[string]` | The `protocol` of each port (`TCP` or `UDP`), in the same order. |

The four lists are parallel: index *i* of each describes the Service's *i*-th declared port. `bindAddress` and
`connectAddress` are determined for the service host's network namespace. A wrap script that runs the service process in
that namespace (a launcher, `ssh`, or a container with host networking) needs no port handling. One that gives the
process its own network namespace must forward each port in `WrappedService.Ports` with the protocol in
`WrappedService.Protocols`, so that a connection to `connectAddress`:`port` from any host that must reach the Service
(see [How Jobs Are Run](How-Jobs-Are-Run#services)) reaches the process, and must ensure the process can bind
`bindAddress` inside that namespace. A wildcard `bindAddress` (`0.0.0.0`, `::`) works in either case; a loopback
`bindAddress` reaches a forwarded port only with host networking. For example, a Docker wrapper without host networking
passes
`{{ flatten([['-p', string(WrappedService.Ports[i]) + ':' + string(WrappedService.Ports[i]) + '/' + lower(WrappedService.Protocols[i])] for i in range(len(WrappedService.Ports))]) }}`,
which publishes each port on every interface of the host. A wrapper that restricts the host-side binding to the
allocated interface writes `join_host_port(WrappedService.BindAddresses[i], WrappedService.Ports[i])` in place
of the first `string(WrappedService.Ports[i])`.
`WrappedService.Ports` is `list[int]`; with the `SERVICE` extension `repr_sh` accepts `int` and `list[int]` (see the
[Expression Language](2026-02-Expression-Language#226-script-embedding-and-serialization)), so a wrapper may also pass
the whole list as `repr_sh(WrappedService.Ports)`.

Every `Wrapped*` group is in scope throughout the hook's `<Action>` — its *command* and *args*, and its *timeout* and
*cancelation* fields, which resolve at run time — so an `onWrapService*` hook forwards the wrapped action's timeout
with `timeout: "{{WrappedAction.Timeout}}"` exactly as RFC 0008's hooks do.

`WrappedAction.Environment` carries only session-defined variables: variables exported with `openjd_env` — including by
earlier actions that themselves ran via a wrap hook — and entries of entered environments' declarative `variables:`
maps. In the four `onWrapService*` hooks (`SERVICE` extension) it is the session-defined environment that the wrapped
Service action would run with, in the order of [&lt;ServiceActions&gt;](#97-serviceactions): the entered Environments'
*variables* and `openjd_env` exports, then the Service's own *variables*, then the variables its *onEnter* set with
`openjd_env`. Host-inherited variables (`HOME`, `PATH`, `OPENJD_*`, etc.) and host filesystem paths referenced in
`WrappedAction.Command` or `WrappedAction.Args` (for example, `{{Env.File.X}}` resolves to a host path) are not
surfaced; the wrapping environment is responsible for forwarding or path-mapping them into the wrapped execution
context.

The `WrappedAction.*` namespace is the single, standardized surface for every field of the wrapped
`<Action>`. When a future specification adds a field to `<Action>`, it must surface under the same
namespace using the field's PascalCased name (e.g., `WrappedAction.LogMessageTimeout`). New fields gated
by an `@extension` activate under this namespace exactly when that extension is active in the template.
Wrap scripts may reference any field they recognize and must tolerate fields they do not.

The wrap hooks and these template variables were introduced in
[RFC 0008](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0008-environment-wrap-actions.md).

### 4.4. `<EnvironmentVariables>`

An `<EnvironmentVariables>` is a map from `<EnvironmentVariableNameString>`s to `<EnvironmentVariableValueString>`s:

```yaml
<EnvironmentVariableNameString>: <EnvironmentVariableValueString>, # @fmtstring[host]
...
```

#### 4.4.1. `<EnvironmentVariableNameString>`

A string value subject to the following constraints:

1. Allowable characters: Alphanumeric characters in the latin character set, and the underscore ('_') character.
   * Note: This is as recommended in
     [Chapter 8 of IEEE Std 1003.1](https://pubs.opengroup.org/onlinepubs/000095399/basedefs/xbd_chap08.html).
2. Minimum length: 1 character.
3. Maximum length: 256 characters.
4. The first character cannot be a digit.

#### 4.4.2. `<EnvironmentVariableValueString>`

A string value subject to the following constraints:

1. Allowable characters: Any
2. Minimum length: 0 characters
3. Maximum length: 2048 characters

### 4.5. `<EnvironmentParameterDefinition>` `@extension ENV_PARAMS`

An `<EnvironmentParameterDefinition>` declares one value that a Step may supply to the Environment that contains it.
It is a [&lt;JobParameterDefinition&gt;](#2-jobparameterdefinition) of any type available with the `EXPR` extension,
which `ENV_PARAMS` requires, with the same fields and constraints, except as follows. A field that describes the
parameter to tools, such as *userInterface*, *objectType*, or *dataFlow*, has no effect on Job creation or on how the
Job runs, and does not declare the files that the Job reads or writes.

1. *default* — Optional. A [Format String](#73-format-strings) resolved when the Job is created, which may reference the
   values listed in the [`ENV_PARAMS` Scope Summary](#732-env_params-scope-summary). A literal `default` is written as
   for a `<JobParameterDefinition>` of the same type. A `default` that is a single `{{ }}` expression is evaluated with
   the parameter's type as its target type, except that a string it gives a PATH or LIST[PATH] parameter, alone or in a
   list, keeps its text (item 3). Any other `default` resolves to a string, which is converted to the parameter's type
   as a submitted Job Parameter value would be, except that a PATH value is neither joined with any directory nor
   normalized (item 3). A list-typed parameter has no string form, so a list `default` that is not a literal must be a
   single `{{ }}` expression. A parameter without a `default` is required (see
   [&lt;StepDependency&gt;](#32-stepdependency) constraint 7).
2. *Constraints* — The parameter's constraints, such as *allowedValues*, *minLength*, and *item*, apply to each Step's
   effective value, whether supplied by the Step or taken from the `default`, except where the Environment is disabled
   for that Step (see [§3.2.2](#322-effective-environment-parameter-values)). A literal `default`, one that contains no
   `{{ }}`, is also checked at template validation, even when every Step supplies the parameter and even when the
   Environment's *enableIf* disables it for every Step that would take the `default`. Any other `default` is checked
   only for the Steps that take it.
3. *PATH values* — A value of a PATH parameter, and each element of a LIST[PATH] value, is used as given. It is never
   joined with a directory, and it need not be absolute: unlike a PATH Job Parameter, whose value the submitting
   workstation resolves and may use to choose files to send with the Job, an Environment parameter value only reaches
   the Environment's own actions, mapped by the path mapping rules on the Worker Host. A string that becomes such a
   value keeps its text and is not normalized, whether it is a literal, a format string's resolved string, or a string
   that a single `{{ }}` expression gives, alone or as an element of a list. Where the Expression Language would convert
   that string to a `path`, by the target-type coercion of its
   [§1.2.3](2026-02-Expression-Language#123-implicit-type-coercion) or the list-literal element coercion of its
   [§1.2.6](2026-02-Expression-Language#126-list-literal-type-inference), the string is kept instead: `"{{ 'a//b/' }}"`
   is `a//b/`, and `"{{ ['c//d', './e'] }}"` is the list of `c//d` and `./e`. A result that is already a `path`, such as
   that of `"{{ path('a//b/') }}"`, is that path's string form, `a/b`, since values resolve with the POSIX path
   semantics of template scope ([Expression Language §1.2.1](2026-02-Expression-Language#121-expression-types)). The value's
   constraints are checked when the Job is created, against the unmapped value, and path mapping on the Worker Host does
   not re-check them.
4. *RANGE_EXPR values* — *minLength* and *maxLength* check both the value as written and its canonical form (see
   [§2.10](#210-jobrangeexprparameterdefinition-extension-expr)). The value as written is the literal's string, a format
   string's resolved string, or the string result of a single `{{ }}` expression. A single expression whose result is
   a `range_expr`, such as `{{Param.Frames}}`, has only its canonical form.
5. *Value length* — A STRING or PATH effective value, and each element of a LIST[STRING] or LIST[PATH] effective
   value, must be at most 1024 characters, the maximum length of a
   [&lt;JobParameterStringValue&gt;](#25-jobparameterstringvalue). This holds whether the Step supplies the value or
   it comes from the `default`, and whether the value is a literal or a resolved format string. It is one of the
   parameter's constraints (item 2), so it is not checked where the Environment is disabled for the Step.

> **NOTE:** Take path values from PATH Job Parameters, through `RawParam.<name>`, so that they have the path format the
> Job's path mapping rules expect. A literal path is portable only across submitters that use its path format. A
> host-local path that an Environment Template owns and that needs no path mapping is better declared as a STRING.

Within the Environment that defines it, an Environment parameter is referenced as `Env.Param.<name>` and
`Env.RawParam.<name>` (see [Value References](#731-value-references)).

Environment parameters were introduced in
[RFC 0010](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0010-environment-parameters.md).

## 5. `<Action>`

An Action is a specific command with arguments that is run on a host. An `<Action>` is the object:

```yaml
command: <CommandString> # @fmtstring[host]
args: [ <ArgString>, ... ] # @optional @fmtstring[host]
timeout: <posinteger> # @optional
timeout: <posinteger> | <posintstring> # @optional @fmtstring @extension FEATURE_BUNDLE_1
cancelation: <CancelationMethod> # @optional
```

Where `<posintstring>` is a string whose value is the string representation of a
positive integer value in base-10, with optional white space around it
(see [Numeric strings](#75-numeric-strings)), and:

1. *command* — A [Format String](#73-format-strings) containing the name of a runnable command that is run on a Worker
   host.
2. *args* — An array of [Format Strings](#73-format-strings) that will be passed as arguments to the **command** when the
   command is run on the host.
3. *timeout* — The positive number of seconds that the command is given to successfully run to completion. A command that
   does not return before the timeout is canceled and is treated as a failed
   run. Can only be a `<posintstring>` when using the extension `FEATURE_BUNDLE_1`.
   When the value is a single whole-field interpolation expression (`"{{ ... }}"` with no
   surrounding text), its target type is `int?` per the
   [expression evaluation type](2026-02-Expression-Language#expression-evaluation-types) rules:
   a `null` result is treated as if the field were not provided (the defaults below apply), and a
   non-null result MUST be a positive integer.

   The default timeout, if not provided, depends on the action:

   | Action container | Action | Default |
   | --- | --- | --- |
   | `<StepActions>` | `onRun` | *no timeout* |
   | `<EnvironmentActions>` | `onEnter` | *no timeout* |
   | `<EnvironmentActions>` | `onWrapEnvEnter` <sup>2</sup> | *no timeout* |
   | `<EnvironmentActions>` | `onWrapTaskRun` <sup>2</sup> | *no timeout* |
   | `<EnvironmentActions>` | `onWrapEnvExit` <sup>2</sup> | 300 seconds (five minutes) <sup>1</sup> |
   | `<EnvironmentActions>` | `onExit` | 300 seconds (five minutes) <sup>1</sup> |
   | `<ServiceActions>` | `onEnter` <sup>3</sup> | *no timeout* |
   | `<ServiceActions>` | `onRun` <sup>3</sup> | *no timeout* |
   | `<ServiceActions>` | `onHealthCheck` <sup>3</sup> | 30 seconds |
   | `<ServiceActions>` | `onExit` <sup>3</sup> | 300 seconds (five minutes) <sup>1</sup> |
   | `<EnvironmentActions>` | `onWrapServiceEnter` <sup>2, 3</sup> | *no timeout* |
   | `<EnvironmentActions>` | `onWrapServiceRun` <sup>2, 3</sup> | *no timeout* |
   | `<EnvironmentActions>` | `onWrapServiceHealthCheck` <sup>2, 3</sup> | 30 seconds |
   | `<EnvironmentActions>` | `onWrapServiceExit` <sup>2, 3</sup> | 300 seconds (five minutes) <sup>1</sup> |

   <sup>1</sup> Environment exit actions are treated specially. Job schedulers may provide the
   ability to cancel jobs, steps, and tasks. A reasonable default expectation should be that
   OpenJobDescription sessions are able to end and cleanup within a bound duration of time.

   <sup>2</sup> Available with the `WRAP_ACTIONS` extension. The wrap hook's `timeout` field bounds
   the wrap script on the host (infrastructure-side); the `WrappedAction.Timeout` template variable
   carries the wrapped action's timeout (workload-side). When the wrapped action specified no
   timeout, the variable is `null` (it is typed `int?`). Wrap scripts must propagate the wrapped
   timeout to the underlying execution runtime where the runtime exposes a timeout mechanism, and
   should enforce it in-script when the runtime exposes none. Wrap scripts must treat `null` as
   "no timeout" and omit the underlying runtime's timeout flag in that case.

   <sup>3</sup> Available with the `SERVICE` extension. A `timeout` on a Service's `onRun` action is measured from
   launch; its expiry is an instance failure of the Service while the scope has work and no end of its current Service
   Session has been decided (see [How Jobs Are Run](How-Jobs-Are-Run#service-failure-and-restart); [lifecycle constraint
   10](How-Jobs-Are-Run#service-lifecycle) says when one that comes due near `onRun`'s exit does not apply, and
   [§9.4](#94-servicehealthcheck) `COMMAND` says the same for an `onHealthCheck` invocation). Each `onWrapService*` hook
   has the default of the Service action it wraps.

4. *cancelation* — If defined, provides details regarding how this action should be canceled. If not provided, then it is
   treated as though provided with `<CancelationMethodTerminate>`.

The host uses the return code of the **command** run to determine success or failure of the Action. A zero exit code
indicates success, and any non-zero exit code indicates failure. A timeout also indicates failure.

The Action completes when the direct command exits. Closing or redirecting the command's STDOUT or STDERR stream does
not complete the Action, and the host must not terminate a still-running command only because those streams closed. The
Action's timeout and cancelation remain active while the host waits for the command.

A descendant process started by the command does not extend the Action's lifetime, including when it inherits the
command's STDOUT or STDERR stream. An implementation may drain output that is already in flight for at most 10 seconds
after the command exits, but must then complete the Action without waiting for descendants to close inherited streams.
The Action's timeout continues to apply during this drain. Whether a descendant remains running is governed by the host's
process-management policy; a template that relies on one must arrange its lifecycle and cleanup explicitly.

### 5.1. `<CommandString>`

A [Format String](#73-format-strings) subject to the following constraints:

1. Characters allowed: Any unicode character except those in the Cc unicode character category. Note that the specific
   operating system that the command is run on will impose its own additional restrictions on permitted characters.
2. Minimum length: 1 character.
3. Maximum length: There is no maximum string length imposed by this specification. Note that the specific operating
   system that the command is run on will impose its own maximum length.

### 5.2. `<ArgString>`

A [Format String](#73-format-strings) subject to the following constraints:

1. Characters allowed: Any unicode character except those in the Cc unicode character category. Note that the specific
   operating system that the command is run on will impose its own additional restrictions on permitted characters.
2. Minimum length: 0 characters.
3. Maximum length: There is no maximum string length imposed by this specification. Note that the specific operating
   system that the command is run on will impose its own maximum length.

### 5.3. `<CancelationMethod>`

The cancellation method defines the process by which an action is canceled.

```bnf
<CancelationMethod> ::= <CancelationMethodTerminate> | <CancelationMethodNotifyThenTerminate>
```

The *mode* value selects between the two forms. When using the `FEATURE_BUNDLE_1` extension, *mode*
may instead be a [Format String](#73-format-strings):

```yaml
mode: "TERMINATE" | "NOTIFY_THEN_TERMINATE"
mode: "TERMINATE" | "NOTIFY_THEN_TERMINATE" | <fmtstring> # @fmtstring @extension FEATURE_BUNDLE_1
notifyPeriodInSeconds: <posinteger> | <posintstring> # @optional @fmtstring @extension FEATURE_BUNDLE_1
```

When *mode* is a format string, the runtime resolves it when it prepares to run the action:

1. If the resolved value is `"TERMINATE"` or `"NOTIFY_THEN_TERMINATE"`, the object is interpreted as
   the corresponding `<CancelationMethod>` form, and MUST then validate against that form's schema.
   A *notifyPeriodInSeconds* whole-field expression that resolves to `null` is treated as if the
   field were not provided (the schema defaults apply).
2. When the value is a single whole-field interpolation expression (`"{{ ... }}"` with no
   surrounding text), its target type is `string?` per the
   [expression evaluation type](2026-02-Expression-Language#expression-evaluation-types) rules: a
   `null` result causes the entire `<CancelationMethod>` object to be treated as if it were not
   provided — the action is canceled as if by `<CancelationMethodTerminate>`, exactly as when the
   template author declares no *cancelation*.
3. Any other resolved value is an error; the runtime MUST fail the action.

The primary use of a format-string *mode* is RFC 0008 wrap hooks forwarding the wrapped action's
cancelation verbatim (see [wrap hook template variables](#431-wrap-hook-template-variables)):

```yaml
cancelation:
  mode: "{{WrappedAction.Cancelation.Mode}}"
  notifyPeriodInSeconds: "{{WrappedAction.Cancelation.NotifyPeriodInSeconds}}"
```

This forwards every case faithfully: a declared mode is reproduced verbatim; a `null` mode (the
wrapped action declared no `<Cancelation>`) drops the whole *cancelation* object; and a `null`
notify period (mode is `TERMINATE` or undeclared) drops that field so the schema default applies.

#### 5.3.1. `<CancelationMethodTerminate>`

An action defined to cancel by this method cancels the running command by sending it a terminal signal.

A `<CancelationMethodTerminate>` is the object:

```yaml
mode: "TERMINATE"
```

The signal sent to the command is:

1. On Posix systems — Send SIGKILL to the entire process tree when a cancel is requested.
2. On Windows systems — Terminate the entire process tree when a cancel is requested.

#### 5.3.2. `<CancelationMethodNotifyThenTerminate>`

An action defined to cancel by this method cancels the running command by sending it a notification signal that it should
gracefully shut down, waiting for a period of time for the command to exit, and then sending it a terminal signal if it has
not exited by the end of the waiting period.

A `<CancelationMethodNotifyThenTerminate>` is the object:

```yaml
mode: "NOTIFY_THEN_TERMINATE"
notifyPeriodInSeconds: <posinteger> # @optional
notifyPeriodInSeconds: <posinteger> | <posintstring> # @optional @fmtstring @extension FEATURE_BUNDLE_1 # @optional
```

Where `<posintstring>` is a string whose value is the string representation of a
positive integer value in base-10, with optional white space around it
(see [Numeric strings](#75-numeric-strings)), and:

1. *notifyPeriodInSeconds* — Defines the maximum number of seconds between the two signals. It is possible that the actual
   duration allowed in a particular cancel event will be less than this amount
   if circumstances warrant. Can only be a `<posintstring>` when using the
   extension `FEATURE_BUNDLE_1`.
   1. Maximum value: 600
   2. Defaults:
      * 120 if the Action is the "onRun" action of a `<StepActions>` object.
      * 30 otherwise.
   3. When the value is a single whole-field interpolation expression (`"{{ ... }}"` with no
      surrounding text), its target type is `int?` per the
      [expression evaluation type](2026-02-Expression-Language#expression-evaluation-types) rules:
      a `null` result is treated as if the field were not provided (the defaults above apply), and
      a non-null result MUST be a positive integer within the maximum.

The signals sent to the command are:

1. On Posix systems — Send a SIGTERM, followed by waiting for the notify period in seconds, and then sending SIGKILL to
   the entire process tree if the command is still running.
2. On Windows systems — THIS IS WORK IN PROGRESS. This document will be updated once the Windows implementation has been determined.

Prior to sending the first signal, a file called `cancel_info.json` is written to the Session working directory. The
contents of this file provide an ISO 8601 time in UTC, in the form `<year>-<month>-<day>T<hour>:<minute>:<second>Z`, at
which the notify period will end. This file is in the
[ECMA-404 JavaScript Object Notation (JSON)](https://www.json.org/json-en.html) interchange format with contents:

```json
{
   "NotifyEnd": "<yyyy>-<mm>-<dd>T<hh>:<mm>:<ss>Z"
}
```

Implementation notes:

1. The application that runs the action must watch for the process exit after SIGTERM to detect whether and when the
   cancelation was successful.
2. A process may receive more than one SIGTERM signal with this mode of cancelation. This can occur when the
   application running the action receives a signal of its own that indicates that it must shut down (near)immediately
   while it is waiting for the grace period of a cancel to elapse. These subsequent signals will be accompanied by a
   change to the `cancel_info.json` file in the working directory.

## 6. `<EmbeddedFile>`

A step or environment script can have data attached to it via this mechanism. The embedded data is made available to the
environment/task action(s) as a file within the Session working directory while being run on a host. This file is
written prior to every one of the corresponding actions each time that they are run. The materialized files' permissions
are read-only by only the user under which the task will be run on the worker host.

```bnf
<EmbeddedFile> ::= <EmbeddedFileText>
```

### 6.1. `<EmbeddedFileText>`

Embedding of a plain text file into the template. The *data* provided in the file is written as a plain text file. This
file is written prior to every one of the script's actions each time that they are run.

```yaml
name: <Identifier>
type: "TEXT"
filename: <Filename> # @optional
runnable: <bool> # @optional
data: <DataString> # @fmtstring[host]
endOfLine: enum("AUTO", "LF", "CRLF") # @optional @extension FEATURE_BUNDLE_1
```

* *name* — The name of the embeded file. This value is used in Format String references to this file.
* *filename* — The filename for the written file. This must strictly be the basename of the filename, and not contain any
  directory pathing. (i.e. `foo.txt` not `dir/foo.txt`). Defaults to a random filename if not provided.
* *runnable* — A boolean `True` value indicates that the file written to disk should have its execute-permissions set
  to true. Defaults to `False` if not provided.
* *data* — The string data that will be written to the file exactly as it appears.
* *endOfLine* — The line endings that the embedded file will have when written
to disk. If `AUTO` the embedded file will have the default line endings of the
host operating system. Default is `AUTO`. Requires the `FEATURE_BUNDLE_1` extension.

The fully-qualified path of the file written by the host can be referenced in format strings using the following names:

1. `Task.File.<name>` - If the embedded file is part of a `<StepScript>` object;
2. `Env.File.<name>`- If the embedded file is part of an `<Environment>` object; or
3. `Service.File.<name>` - If the embedded file is part of a `<Service>` object (`SERVICE` extension).

#### 6.1.1. `<Filename>`

A string subject to the following constraints:

* Min length: 1
* Max length: 64. 256 if using extension `FEATURE_BUNDLE_1`.
* Characters allowed: Any characters allowed in filenames on the host operating system.

<a name="data-string"></a>

#### 6.1.2. `<DataString>`

A [Format String](#73-format-strings) subject to the following constraints:

1. Allowed characters: Any
2. Minimum length: 1 character.
3. Maximum length: No length limit is imposed by this specification.

## 7. Strings

### 7.1. `<Identifier>`

A string subject to the following constraints:

1. Allowed characters:
   * Unicode alphanumeric characters in the latin character set.
   * The underscore character ('_').
2. Must start with a letter or underscore character.
3. Minimum length: 1 character
4. Maximum length: 64 characters. 512 characters if using extension `FEATURE_BUNDLE_1`.

### 7.2. `<Description>`

A string value subject to the following constraints:

1. Allowable characters:
   * Any unicode character except those in the Cc unicode character category.
   * Additionally: newline, carriage return, and horizontal tab characters.
2. Minimum length: 1 characters
3. Maximum length: 2048 characters

### 7.3. Format Strings

Some strings within the Job Template are Format Strings which may contain one or
more ***string interpolation expressions***. A string interpolation expression
within a format string is denoted by a double-pair of open and closing curly braces as in:

```
{{ <StringInterpExpr> }}
```

Where:

```bnf
<StringInterpExpr> ::= <ValueReference>
<ValueReference>   ::= <Name>
<Name>             ::= <Name> "." <Identifier> | <Identifier>
```

The `<ValueReference>` in a Format String is the dotted name of a value available
in the system (See: ...). A Format String is resolved by replacing its string
interpolation expressions with the value of the expression. For example, given the
Format String `"The value of Job Parameter 'Name' is: {{ Param.Name }}"` and a value
for the symbol `Param.Name` of "Bob", the resulting resolved string is
`"The value of Job Parameter 'Name' is: Bob"`.

When the `EXPR` extension is enabled, the `<StringInterpExpr>` grammar is extended to support
the full expression language including arithmetic, conditionals, function calls, list operations,
and more. See the [Expression Language](2026-02-Expression-Language#11-extended-format-string-grammar)
specification for the extended grammar, type system, and evaluation semantics.

#### 7.3.1. Value References

|**Value**|**Description**|**Scope**|
|---|---|---|
|`Param.<ParamName>`|Values of the Job parameters are available within the `Param` object. This is the same as `RawParam.<ParamName>` for all parameter types except PATH. For PATH type the value is the input value with applicable path mapping rules applied to it. |All types except PATH are available in every Format String in the Job Template. For PATH type parameters, this is only available within format strings that are within an Environment, StepScript, or (with the `SERVICE` extension) Service *variables* or ServiceScript context.|
|`RawParam.<ParamName>`|Values of the Job parameters are available within the `RawParam` object. This is always the exact input value of the job parameter.|Available in every Format String in the Job Template.|
|`Task.Param.<ParamName>`|Values of task parameters are available within the `Task.Param` object. This is the same as `Task.RawParam.<ParamName>` for all parameter types except PATH. For PATH type the value is the input value with applicable path mapping rules applied to it.|Available within the Step Script Actions and Embedded Files.|
|`Task.RawParam.<ParamName>`|Values of task parameters are available within the `Task.Param` object.|Available within the Step Script Actions and Embedded Files.|
|`Task.File.<name>`|The filesystem location to which the Task Embedded File with key `<name>` has been written.| Available within the Step Script Actions and Embedded Files.|
|`Env.File.<name>`|The filesystem location to which the Environment Attachment with key `<name>` has been written.|Available within the Environment Script Actions and Embedded Files.|
|`Env.Param.<ParamName>`|The value of the Environment parameter `<ParamName>` with which the Session entered the Environment, which is the effective value for every Step whose Tasks the Session runs or, in a Service Session (`SERVICE` extension), the Service's effective value (see [§3.2.2](#322-effective-environment-parameter-values)). Read as `Param.<ParamName>` reads a Job Parameter of its type, with the same types and path mapping. Requires the `ENV_PARAMS` extension.|Available within the Environment that declares the parameter: its `variables`, its `hostRequirements` and `enableIf` (types other than PATH and LIST[PATH]), and its Script's `let`, the `command` and `args` of its Actions, and its Embedded Files. Not available in an Action's `timeout` or `cancelation`, which with `FEATURE_BUNDLE_1` are resolved when the Job is created, in any other Environment, in a Step, or in a Service.|
|`Env.RawParam.<ParamName>`|The same value, read as `RawParam.<ParamName>` reads a Job Parameter of its type. Requires the `ENV_PARAMS` extension.|As for `Env.Param.<ParamName>`.|
|`Service.File.<name>`|The filesystem location to which the Service Embedded File with key `<name>` has been written. Requires the `SERVICE` extension.|Available within the Service Script Actions and Embedded Files of the declaring Service.|
|`Service.<name>.<port>.port`|The port number allocated (or requested) for port `<port>` of Service `<name>`, in the space of that port's `protocol`. The same number is used for binding and for connecting. This is an `int` type. Requires the `SERVICE` extension.|Available within the declaring Service, and within every Service, Step (its Script and its Step Environments), and Job Environment whose `dependencies` list `service: <name>`, and within an Environment Template's `environment` that lists it. A Service a Job Template requires follows the same rule, minus the declaring Service. See [&lt;Service&gt;](#9-service-extension-service) for the scoping rules.|
|`Service.<name>.<port>.bindAddress`|The interface address that the service process must bind to so that every host that must reach the Service (see [How Jobs Are Run](How-Jobs-Are-Run#services)) can reach it: a hostname, an IPv4 literal, or an unbracketed IPv6 literal. This is a `string` type. Requires the `SERVICE` extension.|Available within the declaring Service only; never for a required external Service.|
|`Service.<name>.<port>.connectAddress`|The hostname or IP address that the entities that depend on the Service use to reach port `<port>` of Service `<name>`: a hostname, an IPv4 literal, or an unbracketed IPv6 literal. Join it with a port using `join_host_port` (see [Expression Language](2026-02-Expression-Language#224-string-functions)), which adds the brackets an IPv6 literal needs in a URL. This is a `string` type. Requires the `SERVICE` extension.|As `Service.<name>.<port>.port`.|
|`Session.WorkingDirectory`|The agent is expected to create a local temporary scratch directory for the duration of a Session. This builtin provides the location of that temporary directory. This is the working directory that the Worker Agent uses when running the task.|This is available within all Environment Script Actions & Embedded Files, all Step Script Actions and Embedded Files, and, with the `SERVICE` extension, all Service Script Actions and Embedded Files.|
|`Job.Name`|The resolved name of the Job. This is a `string` type. Requires the `EXPR` extension.|Available in every Format String in the Job Template, except the `name` field of the Job Template itself.|
|`Job.EnvNames`|The `name` of each Environment of the Job, in the order a Session that entered all of them would enter them. This is a `list[string]` type. Requires the `ENV_PARAMS` extension.|See below the table.|
|`Step.Name`|The name of the current Step. This is a `string` type. Requires the `EXPR` extension.|Available within the Step Template scope: `stepEnvironments`, `hostRequirements`, `parameterSpace`, and `script`, and with the `ENV_PARAMS` extension the *parameters* values and *enableIf* of `dependencies` entries.|
|`Session.HasPathMappingRules`|This value can be used to determine whether path mapping rules are available to the Session. Without the `EXPR` extension, it is string valued, with values "true" or "false". With the `EXPR` extension enabled, it is a `bool` type. "true"/`True` means that the path mapping JSON contains path mapping rules. "false"/`False` means that the contents of the path mapping JSON are the empty object.|This is available within all Environment Script Actions & Embedded Files, all Step Script Actions and Embedded Files, and, with the `SERVICE` extension, all Service Script Actions and Embedded Files.|
|`Session.PathMappingRulesFile`|This is a string whose value is the location of a JSON file on the worker node's local disk that contains the path mapping rule substitutions for the Session.|This is available within all Environment Script Actions & Embedded Files, all Step Script Actions and Embedded Files, and, with the `SERVICE` extension, all Service Script Actions and Embedded Files.|
|`<name>` (let binding)|Names bound by `let` in `<StepTemplate>`, `<StepScript>`, `<SimpleAction>`, `<EnvironmentScript>`, or, with the `SERVICE` extension, `<Service>` or `<ServiceScript>`. Names must start with a lowercase letter or underscore (see `<UserIdentifier>`). The type is determined by the expression. Available with the `EXPR` extension.|See [Let Binding Scope Summary](#362-let-binding-scope-summary) for detailed scoping rules.|

`Job.EnvNames` lists the Environments attached from Environment Templates, in the order they are attached, followed by
the Job Template's `jobEnvironments`, in the order the Job Template lists them (see [§1.1](#11-job-template)
*jobEnvironments*). It lists them whatever their `activation`. Step Environments are not included. A name appears once
per Environment, so it
appears twice if two attached Environments share it. An Environment that its `enableIf` disables for some or every Step
is still listed. `Job.EnvNames` is a list, so it is usable only within a `{{ }}` expression or an expression field. It
is not available in an Environment parameter `default` or in the Job Template's `name`. Apart from those two, it is
available in every format string or expression field of a Job Template or Environment Template that is resolved at Job
creation or later. That includes an Environment's `hostRequirements` and `enableIf` and the `let`, actions, and embedded
files of its script. It is concrete at Job creation once the attached Environments are known. It names what the Job has,
not what a particular Step's Sessions enter, so it is the same for every Step and does not by itself affect which Steps
may share a Session.

#### 7.3.2. `ENV_PARAMS` Scope Summary

With the `ENV_PARAMS` extension, these fields are resolved when the Job is created, and may reference only the values
listed. The Job Parameters they reference are those defined in the top-level *parameterDefinitions* of the document that
contains the field, with their merged values (see [§1.2.1](#121-merging-environment-template-parameter-definitions)).

| Location | Can Reference |
|----------|---------------|
| `<StepDependency>` *environment* entry of a `<StepTemplate>`: the *parameters* values and *enableIf* | `RawParam.*` of any type, `Param.*` other than PATH and LIST[PATH], `Job.Name`, `Job.EnvNames`, `Step.Name`, and the names bound by the Step's `let` |
| `<StepDependency>` *environment* entry of a `<Service>` (`SERVICE` extension): the *parameters* values and *enableIf* | `RawParam.*` of any type, `Param.*` other than PATH and LIST[PATH], `Job.Name`, `Job.EnvNames`, and the names bound by the Service's `let` |
| `<Environment>` *hostRequirements*, and the *enableIf* of a *jobEnvironments* entry or of an Environment Template's *environment* | `RawParam.*` of any type, `Param.*` other than PATH and LIST[PATH], `Job.Name`, `Job.EnvNames`, and this Environment's own `Env.RawParam.*` of any type and `Env.Param.*` other than PATH and LIST[PATH] |
| `<Environment>` *enableIf* of a *stepEnvironments* entry | `RawParam.*` of any type, `Param.*` other than PATH and LIST[PATH], `Job.Name`, `Job.EnvNames`, `Step.Name`, and the names bound by the Step's `let` |
| `<EnvironmentParameterDefinition>` *default* | `RawParam.*` of any type, `Param.*` other than PATH and LIST[PATH], and `Job.Name` |

No other scope is available to these fields. In particular, `Task.*`, `Session.*`, `Env.File.*`, and another
Environment's parameters are not available, and an Environment's *hostRequirements* and *enableIf* in a
*jobEnvironments* entry or an Environment Template cannot read `Step.Name` or a Step's `let` bindings.

### 7.4. Template Processing Stages

A Job Template is processed in stages as more information becomes available. At each stage,
different sets of values are known, which determines which format strings can be fully resolved.

| Stage | When | Known Values | Unknown Values | What Happens |
|-------|------|-------------|----------------|--------------|
| **Template validation** | `openjd check` or equivalent | Literal values, parameter type declarations, and the documents the validator is given | Every Job Parameter (`Param.*`, `RawParam.*`), `Job.Name`, `Job.EnvNames`, `Step.Name`, `Task.*`, `Session.*`, every `Env.*` value, and `Service.*`; the value of every format string that contains a `{{ }}` expression; the documents of the submission that the validator is not given, such as the Environment Templates to be attached when it validates a Job Template; the Worker Host and its path mapping rules | Syntax validation, structural checks. With the `EXPR` extension: type checking of expressions using declared parameter types. `Job.Name` and `Step.Name` are available as `unresolved[string]`. With the `ENV_PARAMS` extension: `Env.Param.*` is type-checked against the Environment's *envParameterDefinitions* and `Job.EnvNames` is `unresolved[list[string]]`; literal Environment parameter `default`s, and literal `environment:` values for Job Environments in entries whose *enableIf* is absent or known to be `true`, for an Environment known not to be disabled for the Step ([§7.6](#76-expression-fields) rule 5, and for an Environment with an *exclusiveGroup* the bullets of [&lt;Environment&gt;](#4-environment) on what is known before the Job is created), are checked against their definitions, and PATH and LIST[PATH] Job Parameter defaults are checked as [§2.2](#22-jobpathparameterdefinition) says. |
| **Job creation** | Job submission with parameter values | Every document of the submission, `RawParam.*`, `Param.*` other than PATH and LIST[PATH], `Job.Name`, `Step.Name`, and the value of each format string not annotated `@fmtstring[host]` once it is resolved; with `ENV_PARAMS`, `Job.EnvNames` once [§7.4.1](#741-job-creation-with-env_params) step 1 determines the attached Environments, and, once [§7.4.1](#741-job-creation-with-env_params) step 5 resolves them, each Step's and, with the `SERVICE` extension, each Service's Environment parameter effective values (`Env.RawParam.*`, and `Env.Param.*` other than PATH and LIST[PATH]) | `Task.*`, `Session.*`, `Env.File.*`, `Service.*`; `Param.*` and `Env.Param.*` of PATH and LIST[PATH] type; with `ENV_PARAMS`, an Environment's `Env.Param.*` and `Env.RawParam.*`, and for a Step Environment its Step's `let` bindings, where its *enableIf* or *hostRequirements* are evaluated once for the Job, and a superseded Environment's values that fail to resolve or do not convert ([§7.4.1](#741-job-creation-with-env_params) steps 6 and 8); the value of each format string annotated `@fmtstring[host]` that contains a `{{ }}` expression; the Worker Host and its path mapping rules | Parameter values are bound. Format strings not annotated `@fmtstring[host]` are resolved (e.g., `name`, `parameterSpace` ranges). PATH and `LIST[PATH]` Job Parameter defaults must be relative and are joined with the job template directory (see [§2.2](#22-jobpathparameterdefinition)); relative PATH and `LIST[PATH]` parameter values are joined with the current working directory. With the `EXPR` extension: `let` bindings in `<StepTemplate>` and `<Service>` are evaluated; expressions in TEMPLATE scope are fully evaluated; `Job.Name` and `Step.Name` are concrete. With the `ENV_PARAMS` extension, the steps of [§7.4.1](#741-job-creation-with-env_params) are taken. |
| **Task execution** | On the worker host | All values, including `Task.*`, `Session.*`, `Env.File.*`, `Env.Param.*`, `Env.RawParam.*`, `Service.*`, and path mapping rules | *(none)* | Format strings annotated `@fmtstring[host]` are resolved. Path mapping rules are applied to PATH-type parameters, including PATH and LIST[PATH] Environment parameters (`ENV_PARAMS`). Embedded files are written. With the `EXPR` extension: `let` bindings in `<StepScript>` and `<EnvironmentScript>` are evaluated; all remaining expressions are fully evaluated. |

A check that depends on an [expression field](#76-expression-fields) is made, and an error it finds is reported, at the
first stage at which everything it depends on is known. So such a check is made at template validation when everything
it depends on, such as literal values and an *enableIf*, is known there. What a check depends on includes what decides
whether it applies, such as an *enableIf*, and, where it depends on whether a Step's Sessions enter an Environment,
whether they are known to enter it or known not to enter it, as [&lt;Environment&gt;](#4-environment) says. Such a
check, when it depends on something that is not known at a stage, need not be made there, even when its result is
already certain. [§7.6](#76-expression-fields) rule 5 says when an expression field's value is known, and rule 6 says
which other errors an implementation should report before the Job is created, and which it must not. With `ENV_PARAMS`,
an Environment's *enableIf* and *hostRequirements* are also evaluated at Job creation with some of the values they read
never known, where [§7.4.1](#741-job-creation-with-env_params) steps 6 and 8 say, and those evaluations report only the
errors that hold whatever those values are.

With the `SERVICE` extension, a Service's own actions are resolved at an analogous **Service execution** stage on the
service host: all `Param.*`, `Session.*`, `Service.File.*`, and in-scope `Service.<name>.<port>.*` values are known, and
`<ServiceScript>` `let` bindings are evaluated. `Service.<name>.<port>.*` values are annotated `@fmtstring[host]`: they
are resolved when the scheduler places the Service, and may change whenever the Service begins a new Service Session.
See [&lt;Service&gt;](#9-service-extension-service).

The `@fmtstring` and `@fmtstring[host]` annotations in this specification indicate which stage a format string is
resolved in. An expression field, marked `@expr <type>` (see [§7.6](#76-expression-fields)), states its stage in its own
definition. A format string annotated `@fmtstring` (without `[host]`) is resolved at job creation time. A format string
annotated `@fmtstring[host]` is resolved at task execution time on the worker host or, for a Service's own fields with
the `SERVICE` extension, at service execution on the service host.

With the `EXPR` extension enabled, expressions that reference values not yet known at a given
stage are type-checked using the declared types of those values, catching type errors as early
as possible. That a format string's value is not known does not change which errors the Expression
Language reports when template validation evaluates the expressions in it. See the
[Expression Language](2026-02-Expression-Language) specification for details.

#### 7.4.1. Job Creation with `ENV_PARAMS`

When any document of a submission, the Job Template or an attached Environment Template, lists the `ENV_PARAMS`
extension, Job creation takes these steps in order. A rule that the extension adds for the content of a document still
applies only to a document that lists it ([§1.2](#12-environment-template) item 3). An Environment without `ENV_PARAMS`
active, and, in a Job Template that does not list `ENV_PARAMS`, its Job Environments and every attached Environment from
an Environment Template that does not list `ENV_PARAMS`, behave as [&lt;Environment&gt;](#4-environment) *activation*
says, and a Step's own requirements in a Job Template that does not list it keep the base rules
([§3.3](#33-hostrequirements); step 8). The steps fix when each check is made. When a submission has several errors,
which of them an implementation reports, and in what order, is not specified.

1. The Environment Templates attached to the Job are determined. `Job.EnvNames` is concrete before any TEMPLATE-scope
   expression of the Job, including a Step's `let` bindings, is evaluated.
2. Each *environment* entry's *enableIf* is evaluated.
3. Each entry that names no *jobEnvironments* entry, enabled or disabled, is resolved against the attached Environments
   (see [§3.2.1](#321-resolving-external-environments)). A disabled entry may resolve to several, and then applies to
   each (§3.2.1 item 3).
4. The set of Environments that apply to each Step ([&lt;StepDependency&gt;](#32-stepdependency) constraint 7) is fixed
   from each Environment's *activation* and the Step's entries. An enabled entry requests an `ON_REQUEST` Environment. A
   disabled entry declines a `BY_DEFAULT` one, or, for an `ALWAYS` one, causes the Job to be rejected, naming the Step
   and the Environment (see [&lt;StepDependency&gt;](#32-stepdependency) *enableIf*). It has no effect on an Environment
   without `ENV_PARAMS` active, which is in every Step's set ([&lt;Environment&gt;](#4-environment) *activation*). In a
   Job Template that does not list `ENV_PARAMS`, its Job Environments, and every attached Environment from an
   Environment Template that does not list `ENV_PARAMS`, are in every Step's set too
   ([&lt;Environment&gt;](#4-environment) *activation*).
5. Environment parameter defaults and *environment* entry values are resolved into each Step's effective values.
   Constraint 7 is checked for every Environment in each Step's set, before any *enableIf* of step 6 is evaluated
   ([&lt;StepDependency&gt;](#32-stepdependency) constraint 7).
6. Each Environment's *enableIf* is evaluated for each such Step, with the Step's effective values, in the Job's
   Environment order. Only concrete values are read, except that for a superseded Environment, below, a value that fails
   to resolve or does not convert is read as `unresolved[T]`: an *enableIf* that reads a value that is missing, or, for
   an Environment that is not superseded, fails to resolve or does not convert, is not evaluated for the Step (see
   [§3.2.2](#322-effective-environment-parameter-values) item 2). Where it is `false`, it removes the Environment from
   the Step's set, or, for an Environment whose *activation* is `ALWAYS`, causes the Job to be rejected, naming the Step
   and the Environment (see [&lt;Environment&gt;](#4-environment) *activation*). Once an Environment with an
   *exclusiveGroup* remains in the Step's set, the later Environments of that group are superseded: they are removed
   from the Step's set. The *enableIf* of each is still evaluated for the Step, with the Step's effective values and
   with a value that fails to resolve or does not convert read as `unresolved[T]` of its parameter's type, and an error
   is reported. Its result does not change the Step's set (see [&lt;Environment&gt;](#4-environment) *exclusiveGroup*).
   Then each Environment *enableIf* that this step evaluated for no Step, whatever the reason, is evaluated once for the
   Job, with the values that [&lt;Environment&gt;](#4-environment) *enableIf* says, every `Env.Param.*` and
   `Env.RawParam.*` value among them `unresolved[T]` of its parameter's type. Its errors are reported as that item says,
   and its result is discarded.
7. The checks of the effective values (constraint 6), and every other check over the Step's set of Environments, such
   as the `WRAP_ACTIONS` single-layer rule, are made for the Environments that remain in each Step's set (see
   [§3.2.2](#322-effective-environment-parameter-values)).
8. Each Environment's *hostRequirements* are resolved with each entering Step's effective values. Requirements that
   resolve to nothing are discarded, and an *anyOf* or *allOf* that resolves to no values is an error, as
   [§3.3](#33-hostrequirements) says for the Environment and for the Step's own requirements. They are then combined
   with the Step's own (see [Combined Host Requirements](#333-combined-host-requirements)). They are also resolved, with
   the same checks, for each Step for which the Environment is superseded unless its *enableIf* is `false` for the Step,
   with a value that fails to resolve or does not convert read as `unresolved[T]`, and then once for the Job if they
   were resolved for no Step, whatever the reason, with every `Env.Param.*` and `Env.RawParam.*` value as
   `unresolved[T]`. Errors are reported as [&lt;Environment&gt;](#4-environment) items 5 and 7 say, and these results
   are not combined with any Step's requirements.

Environment parameter PATH and LIST[PATH] values are used as given, never joined with any directory (see
[§4.5](#45-environmentparameterdefinition-extension-env_params)), and a string that becomes such a value keeps its
text (§4.5 item 3).

### 7.5. Numeric strings

`<intstring>`, `<posintstring>`, `<floatstring>`, `<nonnegativefloatstring>` and `<positivefloatstring>` are the string
forms of a number. Each may have white space before and after the number, and that white space is ignored:
`" 7 "` is the `<intstring>` 7, and `"2.5\n"` is the `<floatstring>` 2.5. White space inside the number is not allowed,
so `"1 000"` is not an `<intstring>`, and a string that is empty or holds only white space is not a number.

This applies wherever this specification reads a string as one of these forms:

1. a value written in a template, such as a *default*, a number in the *default* or the item constraints of a
   LIST[INT], LIST[FLOAT] or LIST[LIST[INT]] parameter (see [§2.13](#213-joblistintparameterdefinition-extension-expr),
   [§2.14](#214-joblistfloatparameterdefinition-extension-expr) and
   [§2.16](#216-joblistlistintparameterdefinition-extension-expr)), or an element of a *range* list;
2. the string a [Format String](#73-format-strings) resolves to where one of these forms is expected, such as a
   `<TaskParameterStringValue>` element of an `<IntRangeList>` or a `chunks.defaultTaskCount`; and
3. a value given as a string for an INT or FLOAT Job Parameter when a Job is created, and a number given as a string
   inside a value for a LIST[INT], LIST[FLOAT] or LIST[LIST[INT]] Job Parameter
   (see [§2.13](#213-joblistintparameterdefinition-extension-expr),
   [§2.14](#214-joblistfloatparameterdefinition-extension-expr) and
   [§2.16](#216-joblistlistintparameterdefinition-extension-expr)).

The white space is not part of the value. Where the text a number was written with is kept, as the
[Expression Language](2026-02-Expression-Language#134-float-value-pass-through) does for a float value, the white space
is not part of that text.

*White space* is any character with the Unicode `White_Space` property: U+0009 to U+000D, U+0020, U+0085, U+00A0,
U+1680, U+2000 to U+200A, U+2028, U+2029, U+202F, U+205F and U+3000. No other character is white space here. In
particular U+001C to U+001F, U+200B (zero width space) and U+FEFF (zero width no-break space) are not.

### 7.6. Expression Fields

An *expression field* holds one [Expression Language](2026-02-Expression-Language) expression, written without
`{{ }}`. This specification marks one with `@expr <type>`, where `<type>` is the field's *target type* in the
Expression Language's type notation, for example `@expr bool`. A target type may be a choice of types or `any`, as in
`@expr int | string`, for a field that accepts more than one type. An expression field is not a Format String: no text
surrounds the expression and nothing is interpolated. Expression fields are available only in a document that lists the
`EXPR` extension.

The value of an expression field, in YAML or JSON, is one of:

1. A boolean, integer, or float scalar whose type fits the target type (rule 2), which is used as written: `true` or
   `false` for `bool`, `3` for `int`, `3` or `3.0` for `float`. An integer does not fit `bool`. A string is never read
   this way, so `"true"` is the expression `true`, not the literal. For a target type of `string`, every value is an
   expression, and a constant string is written as a string literal inside it (`"'abc'"`).
2. A string, parsed as a single expression. In YAML, quote it where YAML requires, as in
   `"'Docker' not in Job.EnvNames"`.

A null value is an error. It is not read as an omitted field.

Rules:

1. The expression must parse. `{{` is not part of the expression grammar, so a value written as a Format String
   (`"{{x}}"`) is a parse error. An implementation should say in its message that an expression field takes an
   expression without `{{ }}`.
2. The expression's static type must *fit* the target type, as [Expression Language
   §1.2.3](2026-02-Expression-Language#123-implicit-type-coercion) step 1 defines it. That is, it is the target type,
   or one of the target's choices, or the target is `any`, with list element types fitting element-wise. Of the
   conversions of Expression Language §1.2.3 step 2, only the widening of `int` to `float` applies (element-wise for
   lists), as it does for arithmetic operands (Expression Language §2.1.1). An `int` result for a `float` field becomes
   that `float`. No other conversion applies, so a `string` expression is an error for a `bool` field, whatever its
   text. A field that accepts unrelated types says so in its target type, as in `int | string`.

   Where the target type does not admit `nulltype`, an expression of an optional type `U?` whose `U` fits is also
   accepted, and a `null` result is an error when the expression is evaluated. This holds when the field itself is
   optional, too: a `null` result never means the field was omitted. An expression whose static type is `nulltype` is
   an error unless the target admits it. At template validation, `unresolved[U]` is checked as `U`.
3. Each field's definition gives the scopes the expression may reference and the stage at which it is evaluated. The
   `@fmtstring` annotations do not apply to expression fields.
4. Parse errors, type errors, and references to names that are not available are reported at template validation.
5. Before the stage at which an expression field is evaluated, its value is *known* when it is a boolean, integer, or
   float scalar (item 1), or when its expression, evaluated with each value not yet known as `unresolved[T]` of its
   type, gives a value that is not unresolved. The Expression Language's rules for unknown operands decide which results
   are known ([Expression Language §2.1.6](2026-02-Expression-Language#216-logical-operators), and
   [Conditional Expressions with Unknown Conditions](2026-02-Expression-Language#static-type-checking-via-unresolved-values)).
   The values not yet known at each stage are those the [stage table](#74-template-processing-stages) lists. A `let`
   binding has the value its expression has with them, so one computed only from literals is known.
6. Before the Job is created, an implementation should report an error once it can show that Job creation fails with
   it for every input the Job could be created with. It must not report an error that some of those inputs would avoid.
   The inputs are the Job Parameter values and the documents of the submission that the implementation has not been
   given, such as Environment Templates attached when the Job is created. A check that depends on a field that is not
   known is made, or made again, when the field is evaluated, with its value then. When an expression field is evaluated
   at its own stage, every value it reads is concrete, except where the `ENV_PARAMS` extension evaluates an
   Environment's *enableIf*, or resolves its *hostRequirements*, for a Step for which the Environment is superseded,
   or once for the Job ([&lt;Environment&gt;](#4-environment) items 5–7).

> **NOTE:** With a BOOL Job Parameter `F`, at template validation `"true"` and `"Param.F or true"` are known to be
> `true`, `"Param.F and false"` and `"false if Param.F else false"` are known to be `false`, and `"Param.F"`,
> `"not Param.F"`, `"Param.F and true"`, and `"Param.F or false"` are not known.

With the `ENV_PARAMS` extension, the *enableIf* of an *environment* entry and of an Environment is evaluated in
template scope, not in a host context. `path` values have POSIX semantics whatever path format the Job's paths have,
and no path mapping applies (see [Expression Language §1.2.1](2026-02-Expression-Language#121-expression-types)). A
`let` binding that it reads has its template-scope value. The format strings of an Environment's *hostRequirements* are
also resolved in template scope, without a host, so they cannot read a path-mapped value.

## 8. `<SimpleAction>`

This object is only available in the extension `FEATURE_BUNDLE_1`

A SimpleAction is syntactic sugar for a command with arguments that is run on
a host. It removes some commonly needed boilerplate for the given script
interpreter. In contrast to `<Action>`, `<SimpleAction>` removes the need for the
`command` property, implicitly prefixes the `args` property, and removes the
need for the `embeddedFiles` property.

The behaviour of the syntactic sugar depends on the key it was specified with:

* *bash* - Implicitly creates a Bash embedded file,
`command` becomes `bash`, and `args` get prefixed with the implicitly
generated file. The file extension is `.sh`. `bash` (all lowercase) is
expected to be available in the runtime environment.

  ```yaml
  steps:
    - name: BashStep
      bash:
        let:  # optional, requires EXPR extension
          - output_file = Param.OutputDir / Param.Pattern.with_number(Task.Param.Frame)
        args: ["--additional-argument"] # optional
        script: |
          # bash code here
          echo Output: {{repr_sh(output_file)}}

  ### syntax sugar equivalent to:

  steps:
    - name: BashStep
      script:
        let:
          - output_file = Param.OutputDir / Param.Pattern.with_number(Task.Param.Frame)
        actions:
          onRun:
            command: bash
            args: ["{{Task.File.<implicitly generated file>}}", "--additional-argument"]
        embeddedFiles:
          - name: <implicitly generated file>
            filename: "<implicitly generated file>.sh"
            type: TEXT
            data: |
              # bash code here
              echo Output: {{repr_sh(output_file)}}
  ```

* *cmd* - Implicitly creates a Batch embedded file,
`command` becomes `cmd`, and `args` get prefixed with
`["/C", "{{Task.File.<implicitly generated file>}}"]`. The file extension is
`.bat`. `cmd` (all lowercase) is expected to be available in the runtime environment.

  ```yaml
  steps:
    - name: CmdStep
      cmd:
        args: ["--additional-argument"] # optional
        script: |
          # batch code here

  ### syntax sugar equivalent to:

  steps:
    - name: CmdStep
      actions:
          onRun:
              command: cmd
              args: ["/C", "{{Task.File.<implicitly generated file>}}", "--additional-argument"]
      embeddedFiles:
          - name: <implicitly generated file>
            filename: "<implicitly generated file>.bat"
            type: TEXT
            data:
                # batch code here
  ```

* *node* - Implicitly creates a JavaScript embedded file,
`command` becomes `node`, and `args` get prefixed with the implicitly
generated file. The file extension is `.js`. `node` (all lowercase) is
expected to be available in the runtime environment.

  ```yaml
  steps:
    - name: NodeStep
      node:
        args: ["--additional-argument"] # optional
        script: |
            # JavaScript code here

  ### syntax sugar equivalent to:

  steps:
    - name: NodeStep
      actions:
          onRun:
              command: node
              args: ["{{Task.File.<implicitly generated file>}}", "--additional-argument"]
      embeddedFiles:
          - name: <implicitly generated file>
            filename: "<implicitly generated file>.js"
            type: TEXT
            data:
                # JavaScript code here
  ```

* *powershell* - Implicitly creates a Powershell embedded file,
`command` becomes `powershell`, and `args` get prefixed with
`["-File", "{{Task.File.<implicitly generated file>}}"]`.
The file extension is `.ps1`. `powershell` (all lowercase) is
expected to be available in the runtime environment.

  ```yaml
  steps:
    - name: PowershellStep
      powershell:
        args: ["--additional-argument"] # optional
        script: |
            # powershell code here

  ### syntax sugar equivalent to:

  steps:
    - name: PowershellStep
      actions:
          onRun:
              command: powershell
              args: ["-File", "{{Task.File.<implicitly generated file>}}", "--additional-argument"]
      embeddedFiles:
          - name: <implicitly generated file>
            filename: "<implicitly generated file>.ps1"
            type: TEXT
            data:
                # Powershell code here
  ```

* *python* - Implicitly creates a Python embedded file,
`command` becomes `python`, and `args` get prefixed with the implicitly
generated file. The file extension is `.py`. `python` (all lowercase) is
expected to be available in the runtime environment.

  ```yaml
  steps:
    - name: PythonStep
      python:
        args: ["--additional-argument"] # optional
            # python code here

  ### syntax sugar equivalent to:

  steps:
    - name: PythonStep
      actions:
          onRun:
              command: python
              args: ["{{Task.File.<implicitly generated file>}}", "--additional-argument"]
      embeddedFiles:
          - name: <implicitly generated file>
            filename: "<implicitly generated file>.py"
            type: TEXT
            data:
                # python code here
  ```

A `<SimpleAction>` is the object:

```yaml
let: <LetBindings> # @optional @extension EXPR
script: <DataString> # @fmtstring[host]
args: [ <ArgString>, ... ] # @optional @fmtstring[host]
timeout: <posinteger> | <posintstring> # @optional @fmtstring
cancelation: <CancelationMethod> # @optional
```

Where `<posintstring>` is a string whose value is the string representation of a
positive integer value in base-10, with optional white space around it
(see [Numeric strings](#75-numeric-strings)), and:

1. *let* — An ordered list of expression bindings evaluated once per task. Bound names are available in *script*
   and *args* fields, and can reference `Task.Param.*` values. See: [&lt;LetBindings&gt;](#36-letbindings).
   Requires both the `FEATURE_BUNDLE_1` and `EXPR` extensions.
2. *script* — The [Data String](#data-string) that will be written to the script
   exactly as it appears.
3. *args* — An array of [Format Strings](#73-format-strings) that will be passed
   as arguments to the **command** when the command is run on the host.
4. *timeout* — The positive number of seconds that the command is given to
   successfully run to completion. A command that does not return before the
   timeout is canceled and is treated as a failed run.

   The default timeout, if not provided, depends on the action:

   | Action container | Action | Default |
   | --- | --- | --- |
   | `<StepActions>` | `onRun` | *no timeout* |
   | `<EnvironmentActions>` | `onEnter` | *no timeout* |
   | `<EnvironmentActions>` | `onWrapEnvEnter` <sup>2</sup> | *no timeout* |
   | `<EnvironmentActions>` | `onWrapTaskRun` <sup>2</sup> | *no timeout* |
   | `<EnvironmentActions>` | `onWrapEnvExit` <sup>2</sup> | 300 seconds (five minutes) <sup>1</sup> |
   | `<EnvironmentActions>` | `onExit` | 300 seconds (five minutes) <sup>1</sup> |

   <sup>1</sup> Environment exit actions are treated specially. Job schedulers
   may provide the ability to cancel jobs, steps, and tasks. A reasonable
   default expectation should be that OpenJobDescription sessions are able to
   end and cleanup within a bound duration of time.

   <sup>2</sup> Available with the `WRAP_ACTIONS` extension. The wrap hook's `timeout` field bounds
   the wrap script on the host (infrastructure-side); the `WrappedAction.Timeout` template variable
   carries the wrapped action's timeout (workload-side). When the wrapped action specified no
   timeout, the variable is `null` (it is typed `int?`). See the *timeout* description in
   [&lt;Action&gt;](#5-action).

5. *cancelation* — If defined, provides details regarding how this action should
   be canceled. If not provided, then it is treated as though provided with `<CancelationMethodTerminate>`.

The host uses the return code of the interpreter run to determine success or
failure of the SimpleAction. A zero exit code indicates success, and any
non-zero exit code indicates failure. A timeout also indicates failure.

## 9. `<Service>` `@extension SERVICE`

This object is only available in the extension `SERVICE`, introduced in
[RFC 0009](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0009-service.md). A template
that lists `SERVICE` in `extensions:` must also list `EXPR` and `ENV_PARAMS`
([RFC 0010](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0010-environment-parameters.md));
schedulers must reject templates that list `SERVICE` without both.

A Service is a long-lived process that a scheduler starts before scheduling the Tasks in its scope, keeps READY for the
lifetime of its scope apart from suspension (see [Service scope](#91-service-scope) and [How Jobs Are
Run](How-Jobs-Are-Run#service-lifecycle)), and stops once the scope no longer needs it. A Service publishes one or more
named ports that the scheduler allocates on the Service's host, and every entity that lists the Service in its
`dependencies` can discover the resulting endpoint via the `Service.*` format-string scope. Unlike an Environment, a
Service may be placed on a different Worker Host than the Tasks that use it, in a Session of its own (see [How Jobs Are
Run](How-Jobs-Are-Run#services) for the lifecycle, readiness and health, and failure semantics).

A `<Service>` is the object:

```yaml
name: <ServiceName>
description: <Description> # @optional
let: <LetBindings> # @optional @extension EXPR
dependencies: [ <StepDependency>, ... ] # @optional
hostRequirements: <HostRequirements> # @optional
ports: [ <ServicePort>, ... ]
healthCheck: <ServiceHealthCheck> # @optional
restartPolicy: <ServiceRestartPolicy> # @optional
variables: <EnvironmentVariables> # @optional
script: <ServiceScript>
```

Where:

1. *name* — The Service's identifier, the first component of `Service.*` references to it. See:
   [&lt;ServiceName&gt;](#92-servicename).
2. *description* — A description to apply to the Service. It has no functional purpose, but may appear in UI elements.
   See: [&lt;Description&gt;](#72-description).
3. *let* — An ordered list of expression bindings evaluated once, at job creation, like a `<StepTemplate>`'s *let*.
   Bindings may reference `Param.*`, `RawParam.*`, `Job.Name`, and `Job.EnvNames` (`ENV_PARAMS`), but not `Session.*` or
   `Service.*`, which are not known until the Service is placed. Bound names are available in *hostRequirements*,
   *variables*, and *script*, as a Step's bindings are in its *stepEnvironments*, in the [numeric `@fmtstring`
   fields](#951-numeric-fmtstring-fields) of its *ports*, *healthCheck*, and *restartPolicy*, and in the *parameters*
   values and *enableIf* of the Service's *dependencies* entries. See: [&lt;LetBindings&gt;](#36-letbindings).
4. *dependencies* — The Steps and Services this Service depends on and the Environments it requests, declines, or
   supplies values to, each a [&lt;StepDependency&gt;](#32-stepdependency). The Service is started only once every
   *dependsOn*, *step*, and *service* entry is satisfied and every Service listed by an Environment its Sessions enter
   is READY ([&lt;Environment&gt;](#4-environment) item 8), and is stopped before any Service it depends on, except one
   whose current instance has failed (see [How Jobs Are Run](How-Jobs-Are-Run#service-lifecycle)). A Step dependency
   orders the Service after the Step and nothing more; the Step's output reaches the service host as it reaches any
   later Step, through a `PATH` Job Parameter or other shared storage the scheduler provides. An *environment* entry
   requests, declines, or supplies values to an Environment for the Service's Sessions as a Step's entry does for the
   Step's ([&lt;StepDependency&gt;](#32-stepdependency) *environment*). The values that the *parameters* values and
   *enableIf* of an *environment* entry may reference are given in the [`ENV_PARAMS` Scope
   Summary](#732-env_params-scope-summary). `Step.Name`, which a Step's entries may reference, is not among them, since
   a Service belongs to no Step. Constraints:
    1. Minimum number of elements: If provided, then this list must contain at least one element.
    2. Each entry satisfies [&lt;StepDependency&gt;](#32-stepdependency) constraints 1, 10, and 11, and each
       *environment* entry follows the rules for a Step's entries, as the paragraph before constraint 10 says.
    3. In the graph of [&lt;StepDependency&gt;](#32-stepdependency) constraint 12, a Service that lists, directly or
       through other Services, a Step that is in the Service's own scope is a cycle; a Service that a Job Environment
       lists, directly or through other Services, has in its scope every Step whose Sessions enter that Environment, and
       so can list none of them.
    4. On a Service in an Environment Template, an *environment* entry also follows
       [Environment Template](#12-environment-template) item 6 constraint 5.
5. *hostRequirements* — Describes the requirements on the Worker Host's capabilities that must be satisfied for the
   Service to be placed on the host. [&lt;HostRequirements&gt;](#33-hostrequirements) gives the rules for a Service's
   own *hostRequirements*, including an empty one and requirements that resolve to nothing. The Service's *combined host
   requirements* are these together with the *hostRequirements* of every Environment its Sessions enter, each resolved
   with the Service's effective values and combined as a Step's are (see
   [Combined Host Requirements](#333-combined-host-requirements)). A conflict between them rejects the submission as
   §3.3.3 says, naming the Service in place of the Step. None are formed for an attached Service with an empty scope
   ([§1.2.2](#122-services-from-environment-templates)). A Service Session is placed only on a host that satisfies the
   combined requirements, and their amount capabilities are allocated to the Service Session for its lifetime. They are
   independent of the *hostRequirements* of any Step whose Tasks use the Service. See:
   [&lt;HostRequirements&gt;](#33-hostrequirements).
6. *ports* — The named ports that the Service exposes. See: [&lt;ServicePort&gt;](#93-serviceport).
    1. Minimum number of elements: 1.
    2. Maximum number of elements: 10.
    3. No two elements may have the same value for the *name* property.
    4. No two elements with the same value for the *protocol* property may have the same value for the *port*
       property; a service that speaks TCP and UDP on one number gives it explicitly on both ports, and ports whose
       *port* is not provided are allocated independently in each protocol's space.
7. *healthCheck* — The probe by which the scheduler determines that an instance of the Service is ready to accept
   traffic and, once it is, that it remains healthy. If not provided, defaults to `{ type: TCP_CONNECT }` applied to
   every declared TCP port. A Service none of whose ports is TCP must provide a *healthCheck* of type `STDOUT` or
   `COMMAND`; a `TCP_CONNECT` check, given or defaulted, would have no port to probe. A Service with a TCP port that
   does not accept connections as soon as the Service can serve, such as a metrics port opened late, should provide a
   *healthCheck* that names its ports or uses another type, since the default probes every TCP port. See:
   [&lt;ServiceHealthCheck&gt;](#94-servicehealthcheck).
8. *restartPolicy* — What the scheduler does when the Service fails while its scope has work. If not provided,
   defaults to `{ maxRestarts: 0 }`: the Service is not relaunched after a failure, and its failure fails the scope.
   See:
   [&lt;ServiceRestartPolicy&gt;](#95-servicerestartpolicy).
9. *variables* — A set of environment variable name/value pairs, with the values being [Format
   Strings](#73-format-strings) that are resolved when the Service is started, that are set in the process environment
   of every action of the Service's *script*. See: [&lt;EnvironmentVariables&gt;](#44-environmentvariables). Neither these variables nor those the Service's *onEnter*
   sets with `openjd_env` (see [&lt;ServiceActions&gt;](#97-serviceactions)) are propagated to the entities in the
   Service's scope.
10. *script* — The actions that the Service runs on its host. See: [&lt;ServiceScript&gt;](#96-servicescript).

The format string scopes available to format strings within a `<Service>` are:

1. `Param.*` and `RawParam.*` — Values of Job Parameters. `PATH`-typed `Param.*` values are available in the Service's
   *variables* and *script*, with the service host's path mapping applied, and not in `<Service>.let` or
   *hostRequirements*, which are resolved at job creation.
2. `Session.*` — Values such as the Service's working directory. `Session.WorkingDirectory` refers to the Service's own
   Session's working directory on the service host, not to the working directory of any Session running Tasks. A Service
   Session receives path mapping rules like any Session; `Session.HasPathMappingRules` and
   `Session.PathMappingRulesFile` describe the rules for the service host, and the rules file is written to the Service
   Session's working directory.
3. `Service.File.*` — The filesystem location of embedded files defined within this Service's *script*.
4. `Service.<name>.<port>.*` — The endpoint of this Service's own ports and, under the visibility rule below, of the
   Services this Service lists in its *dependencies*.
5. `Job.Name` and `Job.EnvNames`.
6. Names bound by `let` in the `<Service>` and in the `<ServiceScript>`.

A Step, Service, or Job Environment may reference `Service.<name>.<port>.port` and
`Service.<name>.<port>.connectAddress` if and only if it lists `service: <name>` in its `dependencies`; a Step's Step
Environments share the Step's list, and the Service `<name>` itself sees all three values. For a required Service,
`<port>` must be one the requirement lists. In detail, the `Service.<name>.<port>.*` values of a Service `<name>` declared in the document's `services` or, in a Job Template,
declared by an entry of `externalServices`, are in scope in:

1. The Service `<name>` itself (all three values), when it is declared in `services`.
2. Any Service of the document's `services` that lists `service: <name>` in its `dependencies` (`port` and
   `connectAddress` only): its actions, *variables*, embedded files, and `<ServiceScript>.let`.
3. In a Job Template, any Step that lists `service: <name>` in its `dependencies`: its `script` (actions, embedded
   files, `let`) and each of its `stepEnvironments` entries (*variables*, actions, embedded files, `let`).
4. In a Job Template, any `jobEnvironments` entry that lists `service: <name>` in its `dependencies` (*variables*,
   actions, embedded files, `let`), whether `<name>` is inline or required.
5. In an Environment Template: the document's `environment` when it lists `service: <name>` in its `dependencies`.

A reference from a Step, Service, or Job Environment that does not list the dependency is a validation error, whether
the Service is inline or required, and the message should name the fix: for example, *Step 'Render' references
`Service.Cache.main.port` but does not list `service: Cache` in `dependencies`*. `bindAddress` is in scope only within
the declaring Service, never for a required Service (see [&lt;ServiceRequirement&gt;](#98-servicerequirement)).

`Service.*` is never in scope in a field resolved at job creation, before any Service is placed: a `hostRequirements`
object, neither a Step's nor a Service's; a `<Service>`'s or a `<StepTemplate>`'s `let`; an `<Action>`'s `timeout`; a
cancelation method's `notifyPeriodInSeconds`; and the [numeric `@fmtstring` fields](#951-numeric-fmtstring-fields) of
`<ServicePort>`, `<ServiceHealthCheck>`, and `<ServiceRestartPolicy>`.

A template that references a `Service.*` value outside these scopes, or that references a Service or port name that it
neither declares nor requires, is invalid and must be rejected before the Job is created.

### 9.1. Service scope

The scope of a Service is the set of Steps whose Tasks depend on it. For a Service declared in a Job Template it is
determined at template validation from the template's `dependencies` lists, except where it depends on which
Environments a Step's or a Service's Sessions enter and that is not known before the Job is created (see the bullets of
[&lt;Environment&gt;](#4-environment) on what is known before the Job is created), when it is determined then. The order
of the `services` list carries no meaning:

1. A Step that lists Service `X` in its `dependencies` is in the scope of `X`.
2. When Service `Y` depends on Service `X`, every Step in `Y`'s scope is in `X`'s scope. `Y` depends on `X` when it lists
   `X`, and when `Y`'s Sessions enter a Job Environment that lists `X` (see [&lt;Environment&gt;](#4-environment) item
   8). This applies transitively: a Step is in `X`'s scope when it depends on `X` through any chain of Services.
3. When a Job Environment, including an attached Environment ([§1.2.2](#122-services-from-environment-templates) item
   1), lists Service `X` in its `dependencies`, every Step whose Sessions enter that Environment, as
   [&lt;Environment&gt;](#4-environment) and the Steps' *environment* entries decide for each Step, is in `X`'s scope. A
   Step Environment has no `dependencies` of its own; it follows its Step's.
4. A Service in whose scope no Step falls is unused, and the template must be rejected, naming the Service: at template
   validation, or when the Job is created if the scope is determined only then. A Service listed only by Services that
   are themselves unused is unused.

These rules apply to every Service of the combined Job, inline or external, with one difference: rule 4 rejects an
inline Service with an empty scope, at template validation or, when the scope is determined only then, when the Job is
created, while an external Service with an empty scope is simply never started (see [Services from Environment
Templates](#122-services-from-environment-templates)). An `externalServices` entry is subject to its own form of rule 4:
one that no Step, Service, or Job Environment of the Job Template lists is rejected at template validation, naming the
entry. A Job Environment that lists a Service and that no Step's Sessions enter, such as an `ON_REQUEST` one that no
Step requests, puts no Step in the Service's scope; for an inline Service that nothing else lists, rule 4 then rejects
it. A Service is started before any Task of a Step in its scope and stopped once no such Task remains to be run (see
[How Jobs Are Run](How-Jobs-Are-Run#service-lifecycle)): one whose scope is one Step lives as long as that Step, and one
whose scope is every Step as long as the Job.

### 9.2. `<ServiceName>`

An [&lt;Identifier&gt;](#71-identifier) subject to the additional constraint that it must not be `File`, which is
reserved for `Service.File.*` embedded file references.

### 9.3. `<ServicePort>`

A `<ServicePort>` is the object:

```yaml
name: <Identifier>
port: <posinteger> | <posintstring> # @optional @fmtstring
protocol: enum("TCP", "UDP") # @optional
```

Where:

1. *name* — The name of the port. It is the second component of `Service.<service>.<port>.*` references. Must not be
   `File`, which keeps `Service.<service>.File.*` free for a later scope, such as values or files that a Service
   publishes to the entities that depend on it.
2. *port* — If provided, the Service requires this specific port number on its host, in the space of the port's
   *protocol*; if the scheduler cannot provide it on the chosen host, that is a start failure (see [How Jobs Are
   Run](How-Jobs-Are-Run#service-failure-and-restart)), and relocation to another host may succeed. If not provided, the
   scheduler allocates an available port of the port's *protocol*. Range: 1–65535. Authors should omit this and let the
   scheduler allocate, so that multiple Services and Sessions can share a host. A scheduler should not place two
   Services of one Job that request the same *port* with the same *protocol* on one host, since one of them could not
   start there, and may reject the Job when it is created if it cannot avoid doing so.
3. *protocol* — The transport protocol the service process binds the port with, and which the scheduler uses for any
   publishing or forwarding it performs to make the port reachable (a container port mapping, a firewall rule, a NAT
   entry). One of `TCP` or `UDP`. Default: `TCP`.

Every port, TCP or UDP, is bound and published on the same service host. The service process binds the same *port*
number that its clients connect to, so a scheduler that forwards or publishes a port does so under that number.

`bindAddress` and `connectAddress` are each a hostname, an IPv4 literal, or an IPv6 literal, in bare form: an IPv6
literal is never bracketed. Schedulers should provide a hostname for `connectAddress` when one resolves from every host
that must reach the Service (see [How Jobs Are Run](How-Jobs-Are-Run#services)). Wherever an address and a port are
joined into one string (a URL authority, a `--listen host:port` flag) an IPv6 literal must be bracketed, so templates
must compose such strings with `join_host_port` (see [Expression
Language](2026-02-Expression-Language#224-string-functions)) rather than `{{ addr }}:{{ port }}`.

### 9.4. `<ServiceHealthCheck>`

A `<ServiceHealthCheck>` is one of the following objects, discriminated by the *type* property:

```yaml
type: "TCP_CONNECT"
ports: [ <Identifier>, ... ] # @optional
readinessIntervalSeconds: <posinteger> | <posintstring> # @optional @fmtstring
readinessTimeoutSeconds: <posinteger> | <posintstring> # @optional @fmtstring
healthIntervalSeconds: <posinteger> | <posintstring> # @optional @fmtstring
failureThreshold: <posinteger> | <posintstring> # @optional @fmtstring
```

```yaml
type: "COMMAND"
readinessIntervalSeconds: <posinteger> | <posintstring> # @optional @fmtstring
readinessTimeoutSeconds: <posinteger> | <posintstring> # @optional @fmtstring
healthIntervalSeconds: <posinteger> | <posintstring> # @optional @fmtstring
failureThreshold: <posinteger> | <posintstring> # @optional @fmtstring
```

```yaml
type: "STDOUT"
readinessTimeoutSeconds: <posinteger> | <posintstring> # @optional @fmtstring
healthIntervalSeconds: <posinteger> | <posintstring> # @optional @fmtstring
failureThreshold: <posinteger> | <posintstring> # @optional @fmtstring
```

A health check is one probe mechanism applied in two phases. Before the instance is READY the probe decides readiness:
the first probe runs as soon as `onRun` is launched, a probe runs every *readinessIntervalSeconds* after it, and the
first success makes the instance READY. After the instance is READY the probe decides health: a probe runs every
*healthIntervalSeconds*, and *failureThreshold* consecutive failures make the instance UNHEALTHY, which is an instance
failure (see [How Jobs Are Run](How-Jobs-Are-Run#service-failure-and-restart)). A single successful probe resets the
count. While the count is below the threshold the instance stays READY and nothing changes. For `TCP_CONNECT` and
`COMMAND`, an interval is measured from the end of the previous probe (an `onHealthCheck` invocation ends when its
output drain ends, whether or not it was canceled, as `COMMAND` below says). For a `STDOUT` heartbeat, the scheduler
arms a deadline *healthIntervalSeconds* after the later of READY and the most recent `openjd_service_ready` line; a line
before the deadline is a successful probe and re-arms it, and a deadline that passes without a line is a failed probe
and arms the next.

Where:

1. *type* — The probe mechanism:
    * `TCP_CONNECT` — A probe succeeds when a TCP connection to each of the listed ports (by default, every TCP port
      the Service declares) succeeds. The connection is made from the service host to the allocated `port` on the
      loopback interface, or on `bindAddress` when it is not a wildcard address (`0.0.0.0` or `::`), and is closed
      immediately. A probe fails once any of its connections is refused or fails, and a probe whose connections have not
      all succeeded within *readinessIntervalSeconds* of its start, for a probe made before the instance is READY, or
      within *healthIntervalSeconds*, for one made after, is abandoned and fails.
    * `COMMAND` — A probe is one invocation of the Service's *onHealthCheck* action (see
      [&lt;ServiceActions&gt;](#97-serviceactions)), run in the Service Session concurrently with `onRun` (see
      [Concurrency of onHealthCheck with onRun](#971-concurrency-of-onhealthcheck-with-onrun)). As for every action, the
      invocation's exit status is its process's, and its output may be drained for at most 10 seconds after that process
      exits, with its `timeout` still applying ([§5](#5-action)), except as below; the invocation ends when that drain
      ends, for the interval rule above and for [Concurrency of onHealthCheck with
      onRun](#971-concurrency-of-onhealthcheck-with-onrun) rules 4 and 5. It succeeds when its process exits with status
      0, provided it was not canceled for its `timeout` and its `timeout` does not come due after the scheduler has
      learned of that exit and before the drain ends. Its result is known, and acted on, only when the invocation ends,
      and only while, as far as the scheduler knows, `onRun` is still running ([How Jobs Are
      Run](How-Jobs-Are-Run#service-lifecycle), constraint 10); until then it is a probe in flight, so, for example,
      `readinessTimeoutSeconds` that ends during its drain is acted on as it would be during any probe. The action's own
      `timeout` (default: 30 seconds) bounds one invocation, drain included, except for a `timeout` that the exit
      decides (below): an invocation that, as far as the scheduler knows, is still running when it acts on its `timeout`
      is canceled and has timed out. One whose `timeout` comes due after the scheduler has learned of its process's
      exit, and before its drain ends, has timed out, and its drain ends; the scheduler learns of that exit as [How Jobs
      Are Run](How-Jobs-Are-Run#service-lifecycle) constraint 10 says it learns of `onRun`'s. Whatever the exit status,
      either is one failed probe, as is any exit status other than 0, and none is by itself a failure of the Service. A
      `timeout` that came due before the scheduler learned of the exit, and that it had not yet acted on, does not
      apply: the exit decides the result, and the drain runs as after any exit, within §5's 10 seconds. The scheduler
      may end the drain early, as for `onRun` (constraint 10), and may terminate the invocation's descendants once the
      drain has ended.
    * `STDOUT` — A probe is a line of the form `openjd_service_ready: <message>` written to stdout by the `onRun`
      action, with the same syntax as the other `openjd_*` messages (see [How Jobs Are
      Run](How-Jobs-Are-Run#stdoutstderr-messages)). The first such line makes the instance READY; `<message>` has no
      functional purpose but may be surfaced in UI elements. Later lines are heartbeat probes when
      *healthIntervalSeconds* is given (see the opening paragraph) and have no effect otherwise, the health of the
      instance then being that its `onRun` process is still running.
2. *ports* (`TCP_CONNECT` only) — The names of the ports to probe. Each must be declared in the Service's *ports* and
   have `protocol: TCP`; naming a UDP port is a validation error, since a UDP port cannot accept a connection. Defaults
   to every TCP port the Service declares. Constraints:
    1. Minimum number of elements: If provided, then this list must contain at least one element.
    2. Maximum number of elements: 10, the limit on the Service's *ports*.
    3. No two elements may have the same value.
3. *readinessIntervalSeconds* (`TCP_CONNECT` and `COMMAND` only) — Seconds between probes before the instance is READY.
   Default: 1 for `TCP_CONNECT`, 5 for `COMMAND`. A `STDOUT` check that gives this field must be rejected at template
   validation.
4. *readinessTimeoutSeconds* — The maximum time, measured from the launch of the `onRun` action, that the scheduler
   waits for the instance to become READY. It runs continuously, including while a probe is in progress. If exceeded,
   the instance has failed. Default: 300.
5. *healthIntervalSeconds* — Seconds between probes after the instance is READY. Default: 30 for `TCP_CONNECT` and
   `COMMAND`. For `STDOUT` there is no default: when given, it is the heartbeat interval described under *type*; when
   omitted, no heartbeat is expected.
6. *failureThreshold* — The number of consecutive failed probes after READY (for a `STDOUT` heartbeat, consecutive
   intervals without a line) that make the instance UNHEALTHY. Default: 3. A `STDOUT` check that gives this field
   without *healthIntervalSeconds* must be rejected at template validation, since there is no probe for it to count.

The health check applies to every instance of the Service: after a restart, the new `onRun` must pass a probe before
Tasks in the scope are scheduled again, and is monitored in the same way once it has. Probing stops when the Service's
scope completes, and when the scheduler decides to end the current Service Session (to relaunch the Service in a new
one, to stop it to start it again, or to suspend it), and no probe result in that Service Session after then is a
failure (see [How Jobs Are Run](How-Jobs-Are-Run#service-failure-and-restart)).

### 9.5. `<ServiceRestartPolicy>`

A `<ServiceRestartPolicy>` is the object:

```yaml
maxRestarts: <integer> | <intstring> # @optional @fmtstring
completedTasks: enum("KEEP", "RERUN") # @optional
```

Where:

1. *maxRestarts* — The maximum number of times the scheduler will relaunch the Service after an instance failure or a
   start failure (see [How Jobs Are Run](How-Jobs-Are-Run#service-failure-and-restart)). The initial launch is not a
   restart, so the default of 0 means the Service is not relaunched after a failure, and a Service with `maxRestarts: 2`
   is relaunched at most twice, once after each of its first two failures. A new launch for another reason is not a
   restart and is not counted: after a suspension, when a Service it depends on begins a new Service Session, or when a
   `RERUN` returns a Step of its scope or one it lists (item 2). Must be 0 or greater.
2. *completedTasks* — Whether the results of the Tasks in the Service's scope depend on the state of the Service
   instance they ran against. It decides what happens, when a new instance is launched, to Tasks that completed
   successfully against a previous instance and to Tasks that were running at the time. Tasks not yet started are
   scheduled once the new instance is READY.
    * `KEEP` — The results do not depend on the instance: the Service holds no state that Tasks depend on, or only
      state they can regenerate (a cache). Completed Tasks remain complete, and running Tasks continue, failing and
      retrying under the ordinary Task retry rules if the outage affects them.
    * `RERUN` — The results depend on the instance's state, which a new instance does not have (a coordinator that hands
      out work). Completed Tasks are returned to the scheduling queue and run again, and running Tasks are canceled and
      requeued, except those of a Step that has failed or that is in the scope of a FAILED Service (see [How Jobs Are
      Run](How-Jobs-Are-Run#service-failure-and-restart) step 7).

   A Task returned to the queue by `RERUN` has not failed: the requeue does not use one of the Task's own retries. A
   Task can therefore run again on top of its own retries, once for each restart of some Service, which that Service's
   *maxRestarts* bounds: this Service; a Service it depends on, directly or transitively, whose new Service Session
   forces one on this Service; or a `RERUN` Service whose returned Steps reach this Service through the handling of [How
   Jobs Are Run](How-Jobs-Are-Run#service-failure-and-restart) step 7, directly or through the Services that handling
   stops in turn.

   If *maxRestarts* is greater than 0, *completedTasks* must be provided (for a *maxRestarts* given as a format string,
   checked when it is resolved at job creation). When *maxRestarts* is 0 it may be omitted, and then matters in three
   cases: when a Service this one depends on begins a new Service Session, and when a `RERUN` returns a Step that this
   Service, or a Service it depends on, lists, where in both an omitted value is read as `RERUN` (see [How Jobs Are
   Run](How-Jobs-Are-Run#service-failure-and-restart) steps 7 and 8); and for suspension, since a Service may be
   suspended only if its *completedTasks* is `KEEP` (see [How Jobs Are Run](How-Jobs-Are-Run#service-lifecycle)).

#### 9.5.1. Numeric `@fmtstring` fields

The numeric fields marked `@fmtstring` in [&lt;ServicePort&gt;](#93-serviceport),
[&lt;ServiceHealthCheck&gt;](#94-servicehealthcheck), and [&lt;ServiceRestartPolicy&gt;](#95-servicerestartpolicy) —
`port`; `readinessIntervalSeconds`, `readinessTimeoutSeconds`, `healthIntervalSeconds`, and `failureThreshold`; and
`maxRestarts` — may be given as a format string whose result is the integer, so that a Job Parameter or a
`<Service>.let` binding can supply them. They are resolved at job creation, with the scope of the `<Service>`'s *let*
([Section 9](#9-service-extension-service) item 3). When the value is a single whole-field expression, its target type
is `int?`: a `null` result is treated as if the field were not provided, and a non-null result must satisfy the field's
range.

### 9.6. `<ServiceScript>`

A `<ServiceScript>` is the object:

```yaml
let: <LetBindings> # @optional @extension EXPR
actions: <ServiceActions>
embeddedFiles: [ <EmbeddedFile>, ... ] # @optional
```

1. *let* — An ordered list of expression bindings evaluated once, on the service host, when the Service is started. This
   is the host-context counterpart of the `<Service>`'s *let* and may reference `Session.*`, `Service.File.*`, and
   in-scope `Service.<name>.<port>.*`. Bound names are available in *actions* and *embeddedFiles*.
   See: [&lt;LetBindings&gt;](#36-letbindings).
2. *actions* — The actions to run at the different stages of the Service's lifecycle.
   See: [&lt;ServiceActions&gt;](#97-serviceactions).
3. *embeddedFiles* — Files embedded into the Service that are materialized to the Service's working directory before
   each of the Service's actions is run. See: [&lt;EmbeddedFile&gt;](#6-embeddedfile).
   1. Minimum number of items: If defined, then there must be at least one element in this list.
   2. Maximum number of items: There is no limit on the number of elements in this list.

### 9.7. `<ServiceActions>`

A `<ServiceActions>` is the object:

```yaml
onEnter: <Action> # @optional
onRun: <Action>
onHealthCheck: <Action> # @optional
onExit: <Action> # @optional
```

Where:

1. *onEnter* — A one-time setup action run before the first `onRun` of the Service in a Service Session; it runs once
   per Service Session, not once per launch of *onRun*. It is an ordinary action, like an Environment's `onEnter`: it
   runs to completion and its `timeout` and `cancelation` apply as for any `<Action>`. A non-zero exit status or a
   timeout is a start failure of the Service (see [How Jobs Are Run](How-Jobs-Are-Run#service-failure-and-restart)).
2. *onRun* — The long-lived action whose process is the service. The scheduler starts it, probes it for readiness and
   then for health, and expects it to run until canceled; an exit before then is an instance failure while the scope has
   work and no end of its current Service Session has been decided (see [How Jobs Are
   Run](How-Jobs-Are-Run#service-failure-and-restart)). *onRun*, like every action, completes when its process exits,
   even while its descendants keep its output open ([§5](#5-action)); [How Jobs Are
   Run](How-Jobs-Are-Run#service-lifecycle) constraint 10 says what that exit means for the Service. The scheduler
   should terminate *onRun*'s descendants, but can terminate only those it can find ([How Jobs Are
   Run](How-Jobs-Are-Run#service-lifecycle) constraint 7, and [Service failure and
   restart](How-Jobs-Are-Run#service-failure-and-restart) steps 3 and 6), so an *onRun* that hands the service to a
   container runtime or a service manager, or starts it on another host, should stop it when it is canceled, which needs
   a `NOTIFY_THEN_TERMINATE` cancelation, and should exit when the service exits. The scheduler stops the Service by
   canceling *onRun* according to its `cancelation` method.
3. *onHealthCheck* — A short action the scheduler runs repeatedly, while *onRun* is running, as the probe of a
   `healthCheck` of type `COMMAND`; its exit status is the probe result (see
   [&lt;ServiceHealthCheck&gt;](#94-servicehealthcheck) and
   [Concurrency of onHealthCheck with onRun](#971-concurrency-of-onhealthcheck-with-onrun)). Must be defined if and only
   if the health check type is `COMMAND`. It should be read-only with respect to the Service Session's working
   directory, which it shares with *onRun*.
4. *onExit* — A cleanup action run after the Service's other actions have stopped for the last time in a Service
   Session, whether the Service stopped normally, failed, or was canceled, and whether or not *onRun* was ever launched,
   provided some action of the Service has run in the Session (see [How Jobs Are
   Run](How-Jobs-Are-Run#service-lifecycle) constraint 7). It runs to completion. A non-zero exit status is reported but
   does not change the outcome of the scope.

All four actions run in the Service Session with the format string scopes listed for [&lt;Service&gt;](#9-service-extension-service),
and embedded files are materialized before each of them runs, subject to the rules in
[Concurrency of onHealthCheck with onRun](#971-concurrency-of-onhealthcheck-with-onrun).

   > **NOTE:** When *onExit* does not define a *timeout* the action defaults to 300 seconds, or five minutes, for the
   same reasons as an Environment's *onExit*.

Implementations of this specification must watch the stdout of *onEnter*, *onRun*, and *onExit* for the standard
`openjd_status`, `openjd_progress`, and `openjd_fail` messages, and the stdout of *onRun* for the line
`openjd_service_ready` when the Service's health check *type* is `STDOUT` (for *onHealthCheck*, see [Concurrency of
onHealthCheck with onRun](#971-concurrency-of-onhealthcheck-with-onrun) rule 2). An `openjd_fail` message on *onRun*'s
stdout is itself an instance failure, while the scope has work and no end of its current Service Session has been
decided: the scheduler must cancel *onRun* at once with its cancelation method, and the message is the failure's reason.
An `openjd_fail` message on *onEnter*'s or *onExit*'s stdout marks that action failed when it exits, whatever its exit
status — a start failure or an *onExit* failure respectively — and the message is that failure's reason. See [Service
failure and restart](How-Jobs-Are-Run#service-failure-and-restart).

Implementations must additionally watch the stdout of *onEnter* for `openjd_env`, `openjd_redacted_env`, and
`openjd_unset_env`, with the same syntax and redaction rules as for an Environment's `onEnter` (see
[&lt;Environment&gt;](#4-environment)), including that `openjd_redacted_env` sets the variable only when the document
declares the `REDACTED_ENV_VARS` extension, while its value is redacted from the log regardless. A variable set this way
is set in the process environment of every subsequent action of the same Service Session — every instance of *onRun*,
*onHealthCheck*, and *onExit* — and is retained across relaunches of *onRun* within the Session. The process
environment of a Service's actions is built in this order, later entries taking precedence: the variables of the
Environments the Service Session entered (their *variables* and their `openjd_env` messages, in entry order, as in any
Session), then the Service's own *variables*, then variables set by the Service's *onEnter*. These messages are ignored
when emitted by *onRun*, *onHealthCheck*, or *onExit*.

#### 9.7.1. Concurrency of onHealthCheck with onRun

*onHealthCheck* is the only action in this specification that runs while another action of the same Session, *onRun*,
is running. Every other action in a Session runs one at a time. The following rules apply:

1. Materializing embedded files for one action must not modify any file that a still-running action of the same Session
   was given. Implementations may materialize each invocation's files to a distinct location, so that
   `Service.File.<name>` resolves to a different path in each invocation, or may materialize them once, to one path, and
   leave them in place for every later action, since their content is constant: a Service Session's format string values
   do not change for its lifetime. Either way, a file materialized for one action must remain in place, unchanged, until
   the Service Session ends: materializing a later action's files never removes or replaces an earlier action's. A path
   that *onEnter* captured (for example by exporting `Service.File.<name>` with `openjd_env`) therefore stays valid for
   *onRun* and *onExit*, even when their own `Service.File.<name>` resolves elsewhere.
2. The stdout of *onHealthCheck* is captured to the log, but no `openjd_*` message on it is honored: its result is its
   exit status.
3. Every line of stdout or stderr captured in a Service Session must be attributable to the action that produced it,
   including the output of wrap scripts under the `WRAP_ACTIONS` extension. How the attribution is recorded is
   implementation-defined. An implementation that produces a single plain-text log should tag each line from
   *onHealthCheck* with the action name (for example, `[onHealthCheck] connection refused`) and may leave the lines
   from *onRun* untagged. An implementation may suppress or collapse the output of invocations that succeed, provided
   the full output of every invocation that fails or times out is retained.
4. Invocations of *onHealthCheck* never overlap one another and never run while *onEnter* or *onExit* is running.
5. When the scheduler learns that *onRun* has exited, an invocation in progress is canceled (or, if its own process has
   already exited, its drain is ended), and its result is discarded (see [How Jobs Are
   Run](How-Jobs-Are-Run#service-lifecycle), constraint 10); one in progress when the Service Session ends is canceled
   (or its drain ended) before *onExit* runs.
6. Under the `WRAP_ACTIONS` extension, `onWrapServiceHealthCheck` runs while `onWrapServiceRun` is running. Wrap
   scripts used in a Service Session must tolerate concurrent invocation. Wrappers that execute into an existing
   context (`docker exec`, `ssh`) do; a wrapper that creates a per-invocation exclusive resource does not.

### 9.8. `<ServiceRequirement>`

Available in a Job Template's `externalServices` only.

A `<ServiceRequirement>` declares that the Job Template reads the endpoint of an external Service (see
[Services from Environment Templates](#122-services-from-environment-templates)): a Service that an attached
Environment Template defines, named `name`, with at least the ports listed. It is the Job Template's half of a contract
the scheduler checks at submission, and it makes the Service's endpoint available to the template's format strings
without the template declaring the Service itself.

A `<ServiceRequirement>` is the object:

```yaml
name: <ServiceName>
ports: [ <ServiceRequirementPort>, ... ]
```

Where:

1. *name* — The `name` of the external Service required. See: [&lt;ServiceName&gt;](#92-servicename) and
   [Job Template](#11-job-template) *externalServices* constraint 4.
2. *ports* — The ports of the Service that the Job Template uses. See:
   [&lt;ServiceRequirementPort&gt;](#981-servicerequirementport). Constraints:
    1. Minimum number of elements: 1.
    2. Maximum number of elements: 10.
    3. No two elements may have the same value for the *name* property.

The scheduler matches each requirement at submission
([Services from Environment Templates](#122-services-from-environment-templates) item 2). An entry puts nothing in the
Service's scope by itself; a Step, Service, or Job Environment that uses the Service lists it in `dependencies` as it
would an inline Service, and an entry that nothing lists is rejected at template validation ([Service
scope](#91-service-scope) rule 4). The match checks names and transport protocols only; what a Service speaks on a port
is a convention between the authors of the queue's Environment Template and of the Job Template.

#### 9.8.1. `<ServiceRequirementPort>`

A `<ServiceRequirementPort>` is the object:

```yaml
name: <Identifier>
protocol: enum("TCP", "UDP") # @optional
```

Where:

1. *name* — The `name` of a port the external Service declares. It is the second component of
   `Service.<service>.<port>.*` references. Must not be `File`, as for a [&lt;ServicePort&gt;](#93-serviceport).
2. *protocol* — The transport protocol the Job Template expects the port to carry, matched against the attached
   Service's port at submission ([Services from Environment Templates](#122-services-from-environment-templates) item
   2). One of `TCP` or `UDP`. Default: `TCP`.

### 9.9. Validation

This section indexes the rules the `SERVICE` extension adds; each is stated in full where the pointer leads. Every rule
is checked at template validation, except that the [numeric `@fmtstring` fields](#951-numeric-fmtstring-fields) are
checked when resolved at job creation, the rules marked *(submission)* need the combined Job and are checked at
submission (which is Job creation, [§7.4](#74-template-processing-stages), with the attached Environment Templates), and
these are checked when the Job is created: a cycle with an edge not known at template validation (see
[&lt;StepDependency&gt;](#32-stepdependency) constraint 12), resolving an Environment Template Service's *environment*
entry that does not name its own document's *environment* and checking it under
[&lt;StepDependency&gt;](#32-stepdependency) constraints 5–7 and, where its *enableIf* is not known at template
validation, the `required: false` rule of [Environment Template](#12-environment-template) item 6 constraint 5, and,
like the checks `ENV_PARAMS` adds for a Step, any other check that depends on an *enableIf* not known at template
validation or on an attached Environment, such as the wrap hook check for a Job Template's wrapper, a Service's combined
host requirements, and a scope that depends on which Environments a Step's or a Service's Sessions enter.

| Rule | Stated in |
|---|---|
| Every `Service.*` reference names a declared or required Service and port, appears only where permitted, and the referencing entity lists the Service in its `dependencies` | [Section 9](#9-service-extension-service); [Value References](#731-value-references) |
| No `Service.*` value in a field resolved at job creation | [Section 9](#9-service-extension-service) |
| An Environment's `dependencies` is well formed and absent from `stepEnvironments` | [&lt;Environment&gt;](#4-environment) item 8 constraints 2–4 |
| A wrapping Environment defines the hook for every kind of action that a kind of Session entering it may run | [&lt;EnvironmentActions&gt;](#43-environmentactions) `WRAP_ACTIONS` constraint 6 |
| Every `dependencies` entry is well formed, *environment* entries appear only on Steps and Services, and an Environment Template's Service's enabled *environment* entry that does not name its own document's *environment* gives `required: false`, and its entry for its own *environment* does not ([&lt;StepDependency&gt;](#32-stepdependency) constraint 8) | [&lt;StepDependency&gt;](#32-stepdependency) constraints 1, 10, and 11 and the paragraph before constraint 10; [&lt;Service&gt;](#9-service-extension-service) item 4 constraint 4; [Environment Template](#12-environment-template) item 6 constraint 5 |
| A Service's *environment* entries read only the values available to a Service's entries | [&lt;Service&gt;](#9-service-extension-service) item 4 |
| The `dependencies` graph, including the edges from entering an Environment that lists a Service, is acyclic, with no exception for a Service's own client Environment | [&lt;StepDependency&gt;](#32-stepdependency) constraint 12; [Environment Template](#12-environment-template) item 6 constraint 4 |
| A Service's combined host requirements do not conflict | [&lt;Service&gt;](#9-service-extension-service) item 5 |
| Every inline Service has a non-empty scope, and every `externalServices` entry is listed by some Step, Service, or Job Environment | [Service scope](#91-service-scope) rule 4 |
| Service, requirement, and port names are identifiers other than `File`, unique within their lists, and no requirement shares a `name` with an inline Service | [&lt;ServiceName&gt;](#92-servicename); [&lt;ServicePort&gt;](#93-serviceport) item 1; [&lt;ServiceRequirementPort&gt;](#981-servicerequirementport) item 1; [Section 9](#9-service-extension-service) item 6 constraint 3; [&lt;ServiceRequirement&gt;](#98-servicerequirement) item 2 constraint 3; [Job Template](#11-job-template) items 8 and 9 constraint 3 and *externalServices* constraint 4; [Environment Template](#12-environment-template) item 6 constraint 3 |
| `externalServices` appears only in a Job Template | [Job Template](#11-job-template) *externalServices* constraint 5 |
| `healthCheck` is consistent with `<ServiceActions>`, with `ports`, and with its own `type` | [&lt;Service&gt;](#9-service-extension-service) item 7; [&lt;ServiceHealthCheck&gt;](#94-servicehealthcheck) items 2, 3, and 6; [&lt;ServiceActions&gt;](#97-serviceactions) item 3 |
| No two ports of a Service with the same `protocol` have the same `port` number | [&lt;Service&gt;](#9-service-extension-service) item 6 constraint 4 |
| `completedTasks` is provided when `maxRestarts` is greater than 0 | [&lt;ServiceRestartPolicy&gt;](#95-servicerestartpolicy) item 2 |
| A template that lists `SERVICE` also lists `EXPR` and `ENV_PARAMS` | [Section 9](#9-service-extension-service) |
| An attached wrapping Environment that a Service Session enters defines the `onWrapService*` hooks *(submission)* | [Services from Environment Templates](#122-services-from-environment-templates) item 4 |
| Each `externalServices` entry matches exactly one attached Service *(submission)* | [Services from Environment Templates](#122-services-from-environment-templates) item 2 |

## 10. Additional Information

* The Cc unicode character category is all [C0](https://www.unicode.org/charts/PDF/U0000.pdf)
  and [C1](https://www.unicode.org/charts/PDF/U0080.pdf) characters.
  * This is a category of 65 non-printable characters such as NUL, BEL, Backspace, DEL,
     tab, newline, carriage return, and form feed.

## 11. License

Copyright ©2023 Amazon.com Inc. or Affiliates ("Amazon").

This Agreement sets forth the terms under which Amazon is making the Open Job Description
Specification ("the Specification") available to you.

### 11.1. Copyrights

This Specification is licensed under [CC BY-ND 4.0](https://creativecommons.org/licenses/by-nd/4.0/deed.en).

### 11.2. Patents

Subject to the terms and conditions of this Agreement, Amazon hereby grants to
you a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable
(except as stated in this section) patent license to make, have made, use, offer
to sell, sell, import, and otherwise transfer implementations of the
Specification that implement and are compliant with all relevant portions of the
Specification ("Compliant Implementations"). Notwithstanding the foregoing, no
patent license is granted to any technologies that may be necessary to make or
use any product or portion thereof that complies with the Specification but are
not themselves expressly set forth in the Specification.

If you institute patent litigation against any entity (including a cross-claim
or counterclaim in a lawsuit) alleging that Compliant Implementations of the
Specification constitute direct or contributory patent infringement, then any
patent licenses granted to You under this Agreement shall terminate as of the
date such litigation is filed.

### 11.3. Additional Information

For more info see the [LICENSE file].

[LICENSE FILE]: https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/LICENSE

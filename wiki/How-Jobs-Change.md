# How Jobs Change

A **Job** is built from a **Job Template** and a set of **Job Parameter** values (see
[How Jobs Are Constructed](How-Jobs-Are-Constructed)). Change the template, or change a value, and the Job built from
it changes too. This page walks through what each kind of change does to a Job: which **Steps** change, which **Tasks**
are kept, added, removed or replaced, what a **Worker Host** sees, and which changes affect only the template.

Open Job Description does not define how a render management system updates a Job that is already running. This page
describes the difference between two Jobs, which any such system has to work out first.

The examples use `openjd diff`, the [openjd-rs](https://github.com/OpenJobDescription/openjd-rs) command that compares
two Jobs built from templates. It is marked unstable, so its flags and output may change. Each output on this page was
printed by the version in [openjd-rs#533](https://github.com/OpenJobDescription/openjd-rs/pull/533).

## The rules

These are the rules the examples below follow. Each links to the section that shows it. The specification defines what
one Job is. These rules are how `openjd diff` decides which parts of two Jobs are the same.

1. **Steps are matched by name.** A Step with the same name in both Jobs is the same Step. Renaming a Step removes it
   and adds a new one, and its Tasks are not kept ([§7](#7-steps)).
2. **A Task is identified by its Task parameter values**, such as `Frame=7, Eye=left`. A Task with the same values in
   both Jobs is the same Task, so a system can keep its state. A Task in only one Job is added or removed
   ([§1](#1-changing-a-parameter-value), [§2](#2-changing-the-template-and-its-parameters)).
3. **Adding or removing a Task parameter replaces every Task of the Step**, even when the script never reads it. The
   [Template Schemas](2023-09-Template-Schemas#34-stepparameterspacedefinition) give each Task one value for each Task
   parameter, its coordinates in the parameter space. A new Task parameter gives every Task a new coordinate, and
   removing one takes a coordinate away, so no Task of the new Job has the same values as a Task of the old Job
   ([§4](#4-when-tasks-cant-be-kept)).
4. **`openjd diff` can't match some Steps' Tasks one to one.** When a Step's Tasks are chunked (`CHUNK[INT]`) or
   combined by association (`combination: "(A, B)"`, see
   [`<CombinationExpr>`](2023-09-Template-Schemas#343-combinationexpr)), openjd-rs#533 replaces every Task on any
   change to the Step's `parameterSpace`, including its chunk size. The specification still gives these Tasks their
   own values, so a system that matches them itself can keep more of them ([§4](#4-when-tasks-cant-be-kept)).
5. **A Step's Tasks have no order.** The [Template Schemas](2023-09-Template-Schemas#34-stepparameterspacedefinition)
   map a Step to a set of Tasks. In a Step with no `combination`, reordering the Task parameter definitions keeps the
   same Tasks and changes only the order the Step lists them in. The `openjd diff` that replaces openjd-rs#533 reports
   that order as a change of its own (`TasksReordered`), apart from the Tasks it keeps, adds and removes. A system that
   treats a Step's Tasks as a set can ignore it, and one that stores or shows the Tasks in order can update that
   order. openjd-rs#533, which printed the outputs on this page, replaces the Tasks instead
   ([§4](#4-when-tasks-cant-be-kept)). With RFC 0011 ([§8](#8-conditional-steps)) the order would matter, because
   a dependent Step reads another Step's outputs as lists in its iteration order.
6. **A Job parameter change reaches only what reads it.** When a Job parameter's value changes, the Job name, the
   Steps and the Environments whose resolved values read the parameter change with it. A Step's Tasks change only
   when its parameter space reads the parameter, or, with RFC 0011, its `enableIf` ([§5](#5-what-a-worker-host-sees),
   [§8](#8-conditional-steps)). This rule is about the values of Job parameters. Changing which Task parameters a
   Step defines changes its Tasks whether or not its script reads them (rule 3).
7. **Some changes are only in the template**, such as a description or a
   [`let` binding](2023-09-Template-Schemas#36-letbindings) that nothing reads. The Job built from it is the same
   ([§6](#6-changes-only-the-template-shows)).
8. **A dependency belongs to the dependent Step.** Making `B` depend on `A` changes `B` only
   ([§7](#7-steps)).

The examples run `openjd diff` on one template under two sets of parameter values, or on an old and a new template.
Most examples start with a diff of the two Jobs' templates with the Job parameter values written in, to show where a
change is. In a real Job, a field that a Worker Host resolves, such as `args`, keeps its format strings, and a PATH
value is mapped on the Worker Host ([§5](#5-what-a-worker-host-sees)).

In the commands, `-p` gives both Jobs a value, and `--old-parameter` and `--new-parameter` give one side a value. Each
changed field in the output ends with what caused it: `[template]`, `[parameters]`, or `[both]`. With `--plan`, the
command also prints an apply plan, the ordered writes that turn the old Job into the new one. Each write has a kind,
such as `TaskAppend` or `TaskRemove`, and `kinds:` lists them, so a system can refuse a kind it doesn't support.
The openjd-rs [`diff` specification](https://github.com/OpenJobDescription/openjd-rs/blob/main/specs/cli/diff.md)
describes the flags and the output format.

## 1. Changing a parameter value

The template stays the same. Only the frame range changes.

`frames.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
name: Demo
parameterDefinitions:
  - {name: Frames, type: STRING, default: "1-100"}
steps:
  - name: Render
    parameterSpace:
      taskParameterDefinitions:
        - {name: Frame, type: INT, range: "{{Param.Frames}}"}
    script: {actions: {onRun: {command: render, args: ["{{Task.Param.Frame}}"]}}}
```

**More frames.** The 100 Tasks the old Job has are kept, and 100 Tasks are added.

The old and new Jobs' templates, with the parameters filled in:

```diff
@@ -7,4 +7,4 @@
     parameterSpace:
       taskParameterDefinitions:
-        - {name: Frame, type: INT, range: "1-100"}
+        - {name: Frame, type: INT, range: "1-200"}
     script: {actions: {onRun: {command: render, args: ["{{Task.Param.Frame}}"]}}}
```

```console
$ openjd diff frames.yaml --old-parameter Frames=1-100 --new-parameter Frames=1-200 --plan
frames.yaml: old parameters -> new parameters
~ parameter Frames: 1-100 -> 1-200  [parameters]
~ step Render
    ~ Frame: 1-100 -> 1-200  [parameters]
    tasks: 100 -> 200
      keep   100   Frame 1-100
      add    100   Frame 101-200

1 step changed. Tasks: 100 kept, 100 added, 0 removed.

apply plan:
  1. parameter modify Frames  [ParameterValue]
  2. tasks of Render: keep 100, add 100, remove 0  [TaskAppend]
kinds: ParameterValue, TaskAppend
```

**Fewer frames.** Tasks 51 to 100 are removed. A system that refuses to remove work it already did can refuse the
`TaskRemove` kind.

The old and new Jobs' templates, with the parameters filled in:

```diff
@@ -7,4 +7,4 @@
     parameterSpace:
       taskParameterDefinitions:
-        - {name: Frame, type: INT, range: "1-100"}
+        - {name: Frame, type: INT, range: "1-50"}
     script: {actions: {onRun: {command: render, args: ["{{Task.Param.Frame}}"]}}}
```

```console
$ openjd diff frames.yaml --old-parameter Frames=1-100 --new-parameter Frames=1-50 --plan
frames.yaml: old parameters -> new parameters
~ parameter Frames: 1-100 -> 1-50  [parameters]
~ step Render
    ~ Frame: 1-100 -> 1-50  [parameters]
    tasks: 100 -> 50
      keep   50    Frame 1-50
      remove 50    Frame 51-100

1 step changed. Tasks: 50 kept, 0 added, 50 removed.

apply plan:
  1. parameter modify Frames  [ParameterValue]
  2. tasks of Render: keep 50, add 0, remove 50  [TaskRemove]
kinds: ParameterValue, TaskRemove
```

**No change.** With `--exit-code`, the command exits with 0 when the Jobs are the same and 4 when they differ.

```console
$ openjd diff frames.yaml -p Frames=1-100 --exit-code
frames.yaml: old parameters -> new parameters
no changes
$ echo $?
0
```

## 2. Changing the template and its parameters

`render_v2.yaml` adds a second `Eye` value, and the new side also renders frames 101 to 200. Each line says what caused
it: the `Eye` change comes from the template, and the `Frames` change from the parameters. The Task change combines
both, and keeps the 100 Tasks the two Jobs share.

`render_v1.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
name: Render
parameterDefinitions:
  - {name: Frames, type: STRING, default: "1-100"}
  - {name: Scene, type: PATH}
steps:
  - name: Render
    parameterSpace:
      taskParameterDefinitions:
        - {name: Frame, type: INT, range: "{{Param.Frames}}"}
        - {name: Eye, type: STRING, range: [left]}
    script:
      actions:
        onRun:
          command: render
          args: ["{{Param.Scene}}", "{{Task.Param.Frame}}", "{{Task.Param.Eye}}"]
```

`render_v2.yaml` adds `right` to the `Eye` range. The old and new Jobs' templates, with the parameters filled in:

```diff
@@ -8,6 +8,6 @@
     parameterSpace:
       taskParameterDefinitions:
-        - {name: Frame, type: INT, range: "1-100"}
-        - {name: Eye, type: STRING, range: [left]}
+        - {name: Frame, type: INT, range: "1-200"}
+        - {name: Eye, type: STRING, range: [left, right]}
     script:
       actions:
```

```console
$ openjd diff render_v1.yaml render_v2.yaml -p Scene=//srv/shot010.blend --old-parameter Frames=1-100 --new-parameter Frames=1-200 --plan
render_v1.yaml -> render_v2.yaml
~ parameter Frames: 1-100 -> 1-200  [parameters]
~ step Render
    ~ Frame: 1-100 -> 1-200  [parameters]
    ~ Eye: [left] -> [left, right]  [template]
    tasks: 100 -> 400
      keep   100   Frame 1-100 × Eye left
      add    200   Frame 101-200 × Eye left, right
      add    100   Frame 1-100 × Eye right

1 step changed. Tasks: 100 kept, 300 added, 0 removed.

apply plan:
  1. parameter modify Frames  [ParameterValue]
  2. tasks of Render: keep 100, add 300, remove 0  [TaskAppend]
kinds: ParameterValue, TaskAppend
```

**One change, two causes.** Here the template appends frame 50 to the range, and the new parameters extend `Frames`.
The range change is tagged `[both]`.

`origin_both_v1.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
name: Demo
parameterDefinitions:
  - {name: Frames, type: STRING, default: "1-10"}
steps:
  - name: Render
    parameterSpace:
      taskParameterDefinitions:
        - {name: Frame, type: INT, range: "{{Param.Frames}}"}
    script: {actions: {onRun: {command: render, args: ["{{Task.Param.Frame}}"]}}}
```

`origin_both_v2.yaml` appends `,50` to the range. The old and new Jobs' templates, with the parameters filled in:

```diff
@@ -7,4 +7,4 @@
     parameterSpace:
       taskParameterDefinitions:
-        - {name: Frame, type: INT, range: "1-10"}
+        - {name: Frame, type: INT, range: "1-20,50"}
     script: {actions: {onRun: {command: render, args: ["{{Task.Param.Frame}}"]}}}
```

```console
$ openjd diff origin_both_v1.yaml origin_both_v2.yaml --new-parameter Frames=1-20
origin_both_v1.yaml -> origin_both_v2.yaml
~ parameter Frames: 1-10 -> 1-20  [parameters]
~ step Render
    ~ Frame: 1-10 -> 1-20,50  [both]
    tasks: 10 -> 21
      keep   10    Frame 1-10
      add    11    Frame 11-20,50

1 step changed. Tasks: 10 kept, 11 added, 0 removed.
```

## 3. Two different templates

`shot_v2.yaml` renames the Job, adds a `Codec` parameter, adds `--denoise` to the render command, and adds an `Encode`
Step that depends on `Render`. `params.json` gives both sides their values, and `new_params.yaml` raises `Frames` on the
new side.

`shot_v1.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
name: Shot 42
parameterDefinitions:
  - {name: Frames, type: STRING, default: "1-100"}
  - {name: Scene, type: PATH}
steps:
  - name: Render
    parameterSpace:
      taskParameterDefinitions:
        - {name: Frame, type: INT, range: "{{Param.Frames}}"}
    script:
      actions:
        onRun:
          command: render
          args: ["{{Param.Scene}}", "--frame", "{{Task.Param.Frame}}"]
```

`shot_v2.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
name: Shot 42 (final)
parameterDefinitions:
  - {name: Frames, type: STRING, default: "1-100"}
  - {name: Scene, type: PATH}
  - {name: Codec, type: STRING, default: h264}
steps:
  - name: Render
    parameterSpace:
      taskParameterDefinitions:
        - {name: Frame, type: INT, range: "{{Param.Frames}}"}
    script:
      actions:
        onRun:
          command: render
          args: ["{{Param.Scene}}", "--frame", "{{Task.Param.Frame}}", "--denoise"]
  - name: Encode
    dependencies:
      - dependsOn: Render
    script:
      actions:
        onRun:
          command: encode
          args: ["--frames", "{{Param.Frames}}", "--codec", "{{Param.Codec}}"]
```

`params.json`:

```json
{"Frames": "1-100", "Scene": "//srv/shot042.blend"}
```

`new_params.yaml`:

```yaml
Frames: "1-150"
```

The old and new Jobs' templates, with the parameters filled in:

```diff
@@ -1,15 +1,24 @@
 specificationVersion: jobtemplate-2023-09
-name: Shot 42
+name: Shot 42 (final)
 parameterDefinitions:
   - {name: Frames, type: STRING, default: "1-100"}
   - {name: Scene, type: PATH}
+  - {name: Codec, type: STRING, default: h264}
 steps:
   - name: Render
     parameterSpace:
       taskParameterDefinitions:
-        - {name: Frame, type: INT, range: "1-100"}
+        - {name: Frame, type: INT, range: "1-150"}
     script:
       actions:
         onRun:
           command: render
-          args: ["//srv/shot042.blend", "--frame", "{{Task.Param.Frame}}"]
+          args: ["//srv/shot042.blend", "--frame", "{{Task.Param.Frame}}", "--denoise"]
+  - name: Encode
+    dependencies:
+      - dependsOn: Render
+    script:
+      actions:
+        onRun:
+          command: encode
+          args: ["--frames", "1-150", "--codec", "h264"]
```

The plan writes the Job and its parameters first, then the changed Step and its new Tasks, then the new Step.

```console
$ openjd diff shot_v1.yaml shot_v2.yaml -p file://params.json --new-parameter file://new_params.yaml --plan
shot_v1.yaml -> shot_v2.yaml
~ name: Shot 42 -> Shot 42 (final)  [template]
+ parameter Codec: h264, defined as {default: h264, type: STRING}  [template]
~ parameter Frames: 1-100 -> 1-150  [parameters]
~ step Render
    ~ Frame: 1-100 -> 1-150  [parameters]
    ~ script.onRun.args: [{{Param.Scene}}, --frame, {{Task.Param.Frame}}] -> [{{Param.Scene}}, --frame, {{Task.Param.Frame}}, --denoise]  [template]
    tasks: 100 -> 150
      keep   100   Frame 1-100
      add    50    Frame 101-150
+ step Encode
    tasks: 1 added

1 step changed, 1 added. Tasks: 100 kept, 51 added, 0 removed.

apply plan:
  1. job modify  [JobMetadata]
  2. parameter modify Frames  [ParameterValue]
  3. parameter add Codec  [ParameterAdd]
  4. step modify Render  [StepScript]
  5. tasks of Render: keep 100, add 50, remove 0  [TaskAppend]
  6. step add Encode  [StepAdd]
  7. tasks of Encode: all  [TaskAppend]
kinds: JobMetadata, ParameterValue, ParameterAdd, StepScript, StepAdd, TaskAppend
```

**A `null` value.** The new side's `Frames` is not given, so it takes its default, `1-100`. The old side rendered 200
frames, so 100 Tasks are removed. `--stat` prints one line per Step.

The old and new Jobs' templates, with the parameters filled in:

```diff
@@ -1,15 +1,24 @@
 specificationVersion: jobtemplate-2023-09
-name: Shot 42
+name: Shot 42 (final)
 parameterDefinitions:
   - {name: Frames, type: STRING, default: "1-100"}
   - {name: Scene, type: PATH}
+  - {name: Codec, type: STRING, default: h264}
 steps:
   - name: Render
     parameterSpace:
       taskParameterDefinitions:
-        - {name: Frame, type: INT, range: "1-200"}
+        - {name: Frame, type: INT, range: "1-100"}
     script:
       actions:
         onRun:
           command: render
-          args: ["//srv/shot042.blend", "--frame", "{{Task.Param.Frame}}"]
+          args: ["//srv/shot042.blend", "--frame", "{{Task.Param.Frame}}", "--denoise"]
+  - name: Encode
+    dependencies:
+      - dependsOn: Render
+    script:
+      actions:
+        onRun:
+          command: encode
+          args: ["--frames", "1-100", "--codec", "h264"]
```

```console
$ openjd diff shot_v1.yaml shot_v2.yaml -p file://params.json --old-parameter Frames=1-200 --new-parameter '{"Frames": null}' --stat
shot_v1.yaml -> shot_v2.yaml
~ Render  tasks 200 -> 100  (+0 -100)
+ Encode  tasks 0 -> 1  (+1 -0)
1 step changed, 1 added. Tasks: 100 kept, 1 added, 100 removed.
```

## 4. When Tasks can't be kept

A Task is identified by its Task parameter values, such as `Frame=7, Eye=left`. When a change keeps those values, the
Task is kept. When it changes them, no Task matches, and every Task of the Step is replaced.

**A new Task parameter.** The script never reads `Eye`, but each Task now has a value for it, so every Task is new.

`new_dimension_v1.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
name: Demo
steps:
  - name: Render
    parameterSpace:
      taskParameterDefinitions:
        - {name: Frame, type: INT, range: "1-10"}
    script: {actions: {onRun: {command: render, args: ["{{Task.Param.Frame}}"]}}}
```

`new_dimension_v2.yaml` changes this from `new_dimension_v1.yaml`:

```diff
@@ -6,3 +6,4 @@
       taskParameterDefinitions:
         - {name: Frame, type: INT, range: "1-10"}
+        - {name: Eye, type: STRING, range: [left, right]}
     script: {actions: {onRun: {command: render, args: ["{{Task.Param.Frame}}"]}}}
```

```console
$ openjd diff new_dimension_v1.yaml new_dimension_v2.yaml --plan
new_dimension_v1.yaml -> new_dimension_v2.yaml
~ step Render
    + Eye: [left, right]  [template]
    tasks: 10 -> 20, all replaced (task parameter added or removed)

1 step changed. Tasks: 0 kept, 0 added, 0 removed, 20 replaced.

apply plan:
  1. tasks of Render: replace all  [TaskReplace]
kinds: TaskReplace
```

**Task parameters in a different order.** The same six Tasks exist in both Jobs, listed in a different order. A
Step's Tasks have no order in the specification. The diff reports what changed, and the system applying it decides
whether the order matters. The output below is from openjd-rs#533, which reports the order change as a replacement
of every Task. In the openjd-rs work that replaces it (openjd-rs#620 and the branches stacked on it), the same change
adds, removes and replaces no Task: the diff prints `Render: order changed`, and the plan tags the Step
`TasksReordered`, a kind apart from those for added, removed and replaced Tasks, which a system that treats Tasks as a
set can ignore.

`dimension_order_v1.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
name: Demo
steps:
  - name: Render
    parameterSpace:
      taskParameterDefinitions:
        - {name: Frame, type: INT, range: "1-3"}
        - {name: Eye, type: STRING, range: [left, right]}
    script: {actions: {onRun: {command: render, args: ["{{Task.Param.Frame}}", "{{Task.Param.Eye}}"]}}}
```

`dimension_order_v2.yaml` changes this from `dimension_order_v1.yaml`:

```diff
@@ -5,5 +5,5 @@
     parameterSpace:
       taskParameterDefinitions:
+        - {name: Eye, type: STRING, range: [left, right]}
         - {name: Frame, type: INT, range: "1-3"}
-        - {name: Eye, type: STRING, range: [left, right]}
     script: {actions: {onRun: {command: render, args: ["{{Task.Param.Frame}}", "{{Task.Param.Eye}}"]}}}
```

```console
$ openjd diff dimension_order_v1.yaml dimension_order_v2.yaml --plan
dimension_order_v1.yaml -> dimension_order_v2.yaml
~ step Render
    ~ parameterSpace.taskParameterDefinitions.order: [Frame, Eye] -> [Eye, Frame]  [template]
    tasks: 6 -> 6, all replaced (task parameter definition order changed, so task order changed)

1 step changed. Tasks: 0 kept, 0 added, 0 removed, 6 replaced.

apply plan:
  1. tasks of Render: replace all  [TaskReplace]
kinds: TaskReplace
```

**A different chunk size.** With the `TASK_CHUNKING` extension, a Session runs a chunk of Tasks, here a range of
frames, as one run of the script ([How Jobs Are Run](How-Jobs-Are-Run)). The specification keeps one Task per frame
and lets the scheduler choose the chunks, so a new chunk size leaves the Tasks the same. openjd-rs#533 counts each
chunk as a Task instead. Chunks of 5 and chunks of 10 cover different frames, so it reports every Task replaced.

`chunk_size_v1.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
extensions: [TASK_CHUNKING]
name: Demo
steps:
  - name: Render
    parameterSpace:
      taskParameterDefinitions:
        - {name: Frame, type: "CHUNK[INT]", range: "1-20", chunks: {defaultTaskCount: 5, rangeConstraint: CONTIGUOUS}}
    script: {actions: {onRun: {command: render, args: ["{{Task.Param.Frame}}"]}}}
```

`chunk_size_v2.yaml` changes this from `chunk_size_v1.yaml`:

```diff
@@ -6,4 +6,4 @@
     parameterSpace:
       taskParameterDefinitions:
-        - {name: Frame, type: "CHUNK[INT]", range: "1-20", chunks: {defaultTaskCount: 5, rangeConstraint: CONTIGUOUS}}
+        - {name: Frame, type: "CHUNK[INT]", range: "1-20", chunks: {defaultTaskCount: 10, rangeConstraint: CONTIGUOUS}}
     script: {actions: {onRun: {command: render, args: ["{{Task.Param.Frame}}"]}}}
```

```console
$ openjd diff chunk_size_v1.yaml chunk_size_v2.yaml --plan
chunk_size_v1.yaml -> chunk_size_v2.yaml
~ step Render
    ~ Frame: 1-20 chunks of 5 -> 1-20 chunks of 10  [template]
    tasks: 4 -> 2, all replaced (not an exact plain product: association, chunking, a repeated range value or name, or a task count overflow)

1 step changed. Tasks: 0 kept, 0 added, 0 removed, 2 replaced.

apply plan:
  1. tasks of Render: replace all  [TaskReplace]
kinds: TaskReplace
```

## 5. What a Worker Host sees

A Step's script keeps its format strings, such as `{{Param.Scene}}`, until a Worker Host runs it (see
[How Jobs Are Run](How-Jobs-Are-Run), and the
[Template Processing Stages](2023-09-Template-Schemas#74-template-processing-stages) for which values are known when).
With the `EXPR` extension ([Expression Language](2026-02-Expression-Language)), openjd-rs records, for each Step and
Job Environment, the symbols it reads whose values are known when the Job is created. That record is `resolvedSymTab`.
`openjd diff` compares those values. A parameter change marks exactly the Steps and Environments that read the
parameter.

`shot_expr.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
extensions: [EXPR]
name: "Shot {{Param.Shot}}"
parameterDefinitions:
  - {name: Shot, type: STRING, default: "010"}
  - {name: Count, type: INT, default: 10}
  - {name: Quality, type: INT, default: 2}
jobEnvironments:
  - name: Setup
    variables:
      SHOT_LABEL: "shot-{{Param.Shot}}"
steps:
  - name: Render
    let:
      - last = Param.Count * 10
      - samples = Param.Quality * 64
    parameterSpace:
      taskParameterDefinitions:
        - {name: Frame, type: INT, range: "1-{{last}}"}
    script:
      actions:
        onRun:
          command: render
          args: ["--frame", "{{Task.Param.Frame}}", "--samples", "{{samples}}"]
  - name: Encode
    dependencies:
      - dependsOn: Render
    script:
      actions:
        onRun:
          command: encode
          args: ["--shot", "{{Param.Shot}}"]
```

**A parameter that the Job name, a Job Environment and one Step read.** `Render` doesn't read `Shot`, and it is
unchanged.

The old and new Jobs' templates, with the parameters filled in:

```diff
@@ -1,5 +1,5 @@
 specificationVersion: jobtemplate-2023-09
 extensions: [EXPR]
-name: "Shot 010"
+name: "Shot 020"
 parameterDefinitions:
   - {name: Shot, type: STRING, default: "010"}
@@ -9,5 +9,5 @@
   - name: Setup
     variables:
-      SHOT_LABEL: "shot-010"
+      SHOT_LABEL: "shot-020"
 steps:
   - name: Render
@@ -30,3 +30,3 @@
         onRun:
           command: encode
-          args: ["--shot", "010"]
+          args: ["--shot", "020"]
```

```console
$ openjd diff shot_expr.yaml --old-parameter Shot=010 --new-parameter Shot=020 --plan
shot_expr.yaml: old parameters -> new parameters
~ name: Shot 010 -> Shot 020  [parameters]
~ jobEnvironments[Setup].resolvedSymTab: Param.Shot=010 -> Param.Shot=020  [parameters]
~ parameter Shot: 010 -> 020  [parameters]
~ step Encode
    ~ resolvedSymTab: Param.Shot=010 -> Param.Shot=020  [parameters]
    tasks: 1 unchanged

1 step changed. Tasks: 101 kept, 0 added, 0 removed.

apply plan:
  1. job modify  [JobMetadata]
  2. parameter modify Shot  [ParameterValue]
  3. job environment modify Setup  [EnvSymbols]
  4. step modify Encode  [StepSymbols]
kinds: JobMetadata, ParameterValue, EnvSymbols, StepSymbols
```

**A parameter that a `let` binding reads.** The binding's value is part of what the Worker Host sees, so `samples`
changes from 128 to 192. The Tasks don't change, because the frame range doesn't read `Quality`.

```console
$ openjd diff shot_expr.yaml --old-parameter Quality=2 --new-parameter Quality=3 --plan
shot_expr.yaml: old parameters -> new parameters
~ parameter Quality: 2 -> 3  [parameters]
~ step Render
    ~ resolvedSymTab: Param.Count=10, Param.Quality=2, samples=128 -> Param.Count=10, Param.Quality=3, samples=192  [parameters]
    tasks: 100 unchanged

1 step changed. Tasks: 101 kept, 0 added, 0 removed.

apply plan:
  1. parameter modify Quality  [ParameterValue]
  2. step modify Render  [StepSymbols]
kinds: ParameterValue, StepSymbols
```

**A change to an argument a Worker Host resolves.** `{{Task.Param.Frame}}` is resolved on the Worker Host for each
Task. The script changes but its Tasks are kept, and Tasks that already ran used the old script.

`runtime_task_param_v1.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
name: Demo
steps:
  - name: Render
    parameterSpace:
      taskParameterDefinitions:
        - {name: Frame, type: INT, range: "1-3"}
    script: {actions: {onRun: {command: render, args: ["frame-{{Task.Param.Frame}}"]}}}
```

`runtime_task_param_v2.yaml` changes this from `runtime_task_param_v1.yaml`:

```diff
@@ -6,3 +6,3 @@
       taskParameterDefinitions:
         - {name: Frame, type: INT, range: "1-3"}
-    script: {actions: {onRun: {command: render, args: ["frame-{{Task.Param.Frame}}"]}}}
+    script: {actions: {onRun: {command: render, args: ["--frame", "{{Task.Param.Frame}}"]}}}
```

```console
$ openjd diff runtime_task_param_v1.yaml runtime_task_param_v2.yaml --plan
runtime_task_param_v1.yaml -> runtime_task_param_v2.yaml
~ step Render
    ~ script.onRun.args: [frame-{{Task.Param.Frame}}] -> [--frame, {{Task.Param.Frame}}]  [template]
    tasks: 3 unchanged

1 step changed. Tasks: 3 kept, 0 added, 0 removed.

apply plan:
  1. step modify Render  [StepScript]
kinds: StepScript
```

## 6. Changes only the template shows

Some changes are in the template but not in the Job built from it. The plan has nothing to apply.

**A `let` binding that nothing reads.**

`let_step_unused_v1.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
extensions: [EXPR]
name: Demo
steps:
  - name: Render
    let: ["unused = 1"]
    script: {actions: {onRun: {command: render}}}
```

`let_step_unused_v2.yaml` changes this from `let_step_unused_v1.yaml`:

```diff
@@ -4,4 +4,4 @@
 steps:
   - name: Render
-    let: ["unused = 1"]
+    let: ["unused = 2"]
     script: {actions: {onRun: {command: render}}}
```

```console
$ openjd diff let_step_unused_v1.yaml let_step_unused_v2.yaml --plan
let_step_unused_v1.yaml -> let_step_unused_v2.yaml
~ step Render
    ~ let: [unused = 1] -> [unused = 2]  [template]
    tasks: 1 unchanged

1 step changed. Tasks: 1 kept, 0 added, 0 removed.

apply plan:
  nothing to apply
kinds: none
```

**A parameter's description.**

`param_description_v1.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
name: Demo
parameterDefinitions:
  - {name: Quality, type: STRING, default: low, description: first cut}
steps:
  - name: Render
    script: {actions: {onRun: {command: render}}}
```

`param_description_v2.yaml` changes this from `param_description_v1.yaml`:

```diff
@@ -2,5 +2,5 @@
 name: Demo
 parameterDefinitions:
-  - {name: Quality, type: STRING, default: low, description: first cut}
+  - {name: Quality, type: STRING, default: low, description: final}
 steps:
   - name: Render
```

```console
$ openjd diff param_description_v1.yaml param_description_v2.yaml --plan
param_description_v1.yaml -> param_description_v2.yaml
~ parameter definition Quality.description: first cut -> final  [template]

0 steps changed. Tasks: 1 kept, 0 added, 0 removed.

apply plan:
  nothing to apply
kinds: none
```

## 7. Steps

Steps are matched by name, so renaming a Step removes it and adds a new one. Its Tasks are not kept.

`step_renamed_v1.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
name: Demo
steps:
  - name: Render
    script: {actions: {onRun: {command: render}}}
```

`step_renamed_v2.yaml` changes this from `step_renamed_v1.yaml`:

```diff
@@ -2,4 +2,4 @@
 name: Demo
 steps:
-  - name: Render
+  - name: Beauty
     script: {actions: {onRun: {command: render}}}
```

```console
$ openjd diff step_renamed_v1.yaml step_renamed_v2.yaml --plan
step_renamed_v1.yaml -> step_renamed_v2.yaml
- step Render
    tasks: 1 removed
+ step Beauty
    tasks: 1 added

0 steps changed, 1 added, 1 removed. Tasks: 0 kept, 1 added, 1 removed.

apply plan:
  1. step add Beauty  [StepAdd]
  2. tasks of Beauty: all  [TaskAppend]
  3. step remove Render  [StepRemove]
kinds: StepAdd, StepRemove, TaskAppend
```

**A new dependency.** `Composite` now waits for `Render`. Its Tasks don't change.

`step_dependencies_v1.yaml`:

```yaml
specificationVersion: jobtemplate-2023-09
name: Demo
steps:
  - name: Render
    script: {actions: {onRun: {command: render}}}
  - name: Composite
    script: {actions: {onRun: {command: comp}}}
```

`step_dependencies_v2.yaml` changes this from `step_dependencies_v1.yaml`:

```diff
@@ -5,3 +5,4 @@
     script: {actions: {onRun: {command: render}}}
   - name: Composite
+    dependencies: [{dependsOn: Render}]
     script: {actions: {onRun: {command: comp}}}
```

```console
$ openjd diff step_dependencies_v1.yaml step_dependencies_v2.yaml --plan
step_dependencies_v1.yaml -> step_dependencies_v2.yaml
~ step Composite
    ~ dependencies: [] -> [Render]  [template]
    tasks: 1 unchanged

1 step changed. Tasks: 2 kept, 0 added, 0 removed.

apply plan:
  1. step modify Composite  [StepDependencies]
kinds: StepDependencies
```

## 8. Conditional Steps

This section describes Steps with an `enableIf` field, which
[RFC 0010](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0010-environment-parameters.md) defines for
Environments and [RFC 0011, Control Flow](https://github.com/OpenJobDescription/openjd-specifications/blob/mainline/rfcs/0011-control-flow.md) puts on
Steps. `openjd diff` doesn't support the field yet, so this section has no output. It describes how a change to a
conditional Step is expected to look.

RFC 0011 says that "A statically disabled Step is still part of the Job and is shown as `SKIPPED`, so every Job created
from a template has the same Steps, whatever its parameter values." That keeps Steps matched by name when a parameter
turns a Step on or off:

```yaml
parameterDefinitions:
  - {name: EncodeVideo, type: BOOL, default: false}
steps:
  - name: Encode
    enableIf: "Param.EncodeVideo"
    ...
```

| change | what happens to the Step | to its Tasks |
|---|---|---|
| `EncodeVideo` false to true | enabled | every Task of the Step is added, as for a new Step |
| `EncodeVideo` true to false | disabled (`SKIPPED`) | every Task is removed; Steps that read its outputs get `null` |
| the `enableIf` text changes but gives the same result | none; only the template shows it | none |
| an `enableIf` that reads another Step's output (`Steps.<Name>.Output.*`) | usually decided after the Job is created, at RFC 0011's step input binding, so two Jobs can't be compared on it until both are bound | unknown until then |

Not yet decided:
- What disabling a Step means for Tasks that already ran, and for Steps that already read its outputs.
- Whether a system that updates a Job evaluates a changed late-bound `enableIf` with the outputs it already stores.

## More examples

openjd-rs has a short set of [`openjd diff` examples](https://github.com/OpenJobDescription/openjd-rs/blob/main/crates/openjd-cli/examples/diff/README.md)
with their templates, and its test suite has one case for each field `openjd diff` can report, with each command
and its output: [`specs/cli/diff-cases.md`](https://github.com/OpenJobDescription/openjd-rs/blob/main/specs/cli/diff-cases.md).

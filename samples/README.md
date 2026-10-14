# Open Job Description Sample Templates

This directory contains a set of sample templates for the Open Job Description standard.
The aim with these is to provide a small sampling of just some of the things that you
can do with Open Job Description, and a reference set of demonstrations of template
concepts that you can incorporate in to your own templates.

All samples are provided AS-IS. We strongly recommend that you test all samples thoroughly
before use, and customize the samples as required by your individual needs.

### YAML vs. JSON

The majority of the samples included are written in YAML to allow us to write inline comments and have readable multi-line embedded files. Writing templates in JSON is also supported and a sample is included for comparison/illustrative purposes.

## Contributing

We encourage and welcome your contributions to this repository. Simply open a pull
request on this repository that includes your sample and a modification to this README
to add your sample to the index. We ask that all contributions be in YAML document format,
and follow the [sample template](./sample-template.yaml).

Please see the [CONTRIBUTING guide](../CONTRIBUTING.md) for additional information.

## Samples Index

### Revision v2023-09

| Job Template | Concepts Demonstrated |
| ------ | --------------------- |
| [algorithmic-art](./v2023-09/job_templates/algorithmic-art.yaml) | step environment, step dependencies, task parameter combination, job parameters, path mapping, embedded files, openjd_env, animated video |
| [bash-in-docker](./v2023-09/job_templates/bash-in-docker.yaml) | step environment, embedded files, docker |
| [blender-ffmpeg](./v2023-09/job_templates/blender-ffmpeg.yaml) | step dependencies, embedded files, job parameters, ui metadata |
| [ffmpeg](./v2023-09/job_templates/ffmpeg.yaml) | command arguments, debugging environment, step dependencies, job parameters, ui metadata |
| [host-requirements](./v2023-09/job_templates/host-requirements.yaml) | host requirements |
| [path-mapping](./v2023-09/job_templates/path-mapping.yaml) | path mapping |
| [service-http-assets](./v2023-09/job_templates/service-http-assets.yaml) | SERVICE extension (RFC 0009): Service, a Step's `service:` entry in `dependencies`, service ports, TCP_CONNECT health check, restart policy, openjd_env within a service, join_host_port, embedded files |
| [stdout-messages](./v2023-09/job_templates/stdout-messages.yaml) | stdout messages, embedded files |
| [task-parameter-definition-showcase](./v2023-09/job_templates/task-parameter-definition-showcase.yaml) | task parameters, task parameter combination operators |
| [ui-controls-showcase](./v2023-09/job_templates/ui-controls-showcase.yaml) | job parameters, ui metadata, embedded file |
| [video-sfm-composite](./v2023-09/job_templates/video-sfm-composite.yaml) | ENV_PARAMS extension, per-step environment parameters, optional environment dependencies (`required: false`), `exclusiveGroup` choosing between attached Conda and Docker, `step:` dependencies, multi-application pipeline |

| Environment Template | Concepts Demonstrated |
| ------ | --------------------- |
| [powershell-script](./v2023-09/environment_templates/powershell-script.yaml) | environment, calling embedded file with PowerShell |
| [python-venv](./v2023-09/environment_templates/python-venv.yaml) | environment, openjd_env, embedded file |
| [environment-variables](./v2023-09/environment_templates/environment-variables.yaml) | environment, variables section |
| [conda-env-params](./v2023-09/environment_templates/conda-env-params.yaml) | ENV_PARAMS and EXPR extensions, environment parameters defaulting to job parameters, per-step environment `enableIf`, conda, openjd_env |
| [docker-env-params](./v2023-09/environment_templates/docker-env-params.yaml) | ENV_PARAMS and WRAP_ACTIONS extensions, `activation: ON_REQUEST`, per-step container image, mounts, and GPUs, parameter-dependent environment hostRequirements, LIST[PATH] environment parameter, docker |

## License

All templates in this directory and all of its subdirectories are made available
under the terms of the [Apache License 2.0](./LICENSE).

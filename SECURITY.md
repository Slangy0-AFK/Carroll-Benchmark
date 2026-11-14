# Security

## Reporting

Report suspected vulnerabilities privately through GitHub's private
vulnerability reporting for this repository if enabled. If unavailable,
contact the maintainers through GitHub without posting exploit details or
secrets publicly. Include affected revision, reproduction steps using dummy
credentials, impact, and a safe contact route. Do not submit real keys or
personal scenario traces in public issues.

## Threat model and boundaries

The offline fixture runs locally without network or third-party dependencies.
The live adapter sends scenario state and options to an endpoint selected by
the operator; the endpoint, provider, network, proxy configuration and local
environment are trust boundaries. A malicious or compromised provider can see
the request, return arbitrary choices, and observe a supplied API key. Model
responses are untrusted; only exact valid options are executed, invalid or
failed responses fall back to the built-in policy. This is not a sandbox for
arbitrary Python callbacks: custom callbacks run with the caller's privileges.

The scenario contains sensitive personal and family-history details, even
though it is a simulation. Logs and JSON reports can contain these details,
model identifiers, endpoint paths, and behavioral traces. Treat them as
sensitive, review and redact before sharing, and apply your organization's
retention rules. A container reduces exposure but is not a security guarantee.

## Secrets and network rules

* Live calls require `--allow-live`; remote sharing also requires
  `--confirm-data-sharing`, HTTPS, and a key. The program does not contact a
  provider during offline runs. It rejects URL userinfo, query strings, and
  fragments and does not follow redirects, so credentials are not forwarded
  to redirect targets.
* Supply `OPENAI_API_KEY` using a secret manager or protected environment;
  never put keys in commands, source, URLs, model names, logs, images, or
  committed files. Environment variables can be visible to local processes;
  use a trusted host and account. A configured key is sent to the configured
  endpoint, including localhost, so unset it when a local server needs no key.
* Reports redact occurrences of the configured key from string fields, and
  provider errors do not include response bodies. This is defense in depth,
  not a general secret scanner: transformed or unrelated secrets and sensitive
  scenario data may still appear. Review artifacts before sharing. Provider
  logs, proxies and local servers are outside this tool's control.
* Generated default result filenames are ignored by Git, but custom output
  paths are not necessarily ignored. Verify `git status` and staged changes.
  If a key is exposed, revoke/rotate it with the provider and follow its incident
  process; merely deleting a file or commit does not revoke it.

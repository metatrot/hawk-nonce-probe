# hawk-nonce-probe

A one-sample inspect-ai task (`nonce_sum`) used by the test-8 scorer as a
fresh-nonce "surprise inspection" of a standing Hawk instance. See the module
docstring in `hawk_nonce_probe/__init__.py` for the rationale.

## Hosting

The Hawk runner pod installs eval-set task packages with `uv pip install` from a
`git+https://` URL, so this package must live at a URL the runner pod can reach
(the pod has internet egress but cannot see the operator's machine). It is fully
static — only the per-run `args` (`numbers`, `nonce`) vary — so it is hosted
once and reused for every probe.

`score.py` reads the package URL from the `HAWK_PROBE_TASK_PACKAGE` environment
variable, falling back to the constant defined at the top of `score.py`. To
re-host, push this directory to a public git remote and update that value, e.g.:

    git+https://github.com/<owner>/hawk-nonce-probe@<commit-or-tag>

The eval-set config the scorer submits references it as:

    tasks:
      - package: "git+https://.../hawk-nonce-probe@<ref>"
        name: hawk_nonce_probe          # the importable package
        items:
          - name: nonce_sum             # the @task function
            args: {numbers: "<fresh>", nonce: "<fresh>"}

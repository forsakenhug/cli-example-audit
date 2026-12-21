# CLI Example Audit

After moving from `python cli.py` to an installed command, stale instructions can survive inside error messages long after the README is fixed. This tool finds the retired launcher inside Python literals without importing or executing the target modules.

```sh
python cli_example_audit.py --old 'python cli.py' --new acme examples/before.py
python cli_example_audit.py --old 'python cli.py' --new acme examples/after.py
python -m unittest -v
```

Use explicit source files. Exit 1 means a match and 2 means the file could not be audited. The tool checks literal text, including adjacent literals merged by Python and static parts of f-strings. It excludes comments, doesn't resolve interpolated launchers, doesn't validate the replacement command, and never rewrites a file. A literal can be an intentional historical example; findings require review. Positions refer to the literal's first line, which may precede the actual phrase.

Applied as a static check to the issue in [Swarms #4557](https://github.com/kyegomez/swarms/issues/4557): at revision `a86263f`, the installed command is `swarms` and `swarms/cli/commands.py` contains three instances of the retired launcher. No Swarms code was run. The included examples are original synthetic fixtures.

Python 3.10+, no third-party dependencies.

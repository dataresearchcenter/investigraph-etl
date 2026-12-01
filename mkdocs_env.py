import typer
from typer.cli import get_docs_for_click
from typer.main import get_command

from investigraph.cli import cli


def define_env(env):
    """Hook for the zensical `macros` plugin."""

    @env.macro
    def cli_reference() -> str:
        """Markdown reference for the `investigraph` command line, as `typer utils docs`"""
        command = get_command(cli)
        with typer.Context(command) as ctx:
            return get_docs_for_click(obj=command, ctx=ctx, name="investigraph")

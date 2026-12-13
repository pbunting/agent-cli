# Capture command line arguments and pass them to the Claude client.
import argparse
import sys

class CLI:

    def __init__(self, argv: list[str] | None = None):
        parser = argparse.ArgumentParser(prog="agent", description="A simple Claude agent harness.")
        self.argv = argv if argv is not None else sys.argv[1:]
        parser.add_argument("--prompt", help="Instructions to give the agent.", required=True)
        parser.add_argument("--dir", help="Working directory for the agent to run in.", default=".")
        parser.add_argument("--schema", help="Path to the Dogwood schema file.", default="/etc/agent/agent.cedarschema")
        parser.add_argument("--policy", help="Path to the policy file.", default="/etc/agent/agent.dw")
        self.args = parser.parse_args(self.argv)


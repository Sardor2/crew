"""Run with: python3 -m unittest discover tests"""
import contextlib
import io
import json
import tempfile
import unittest
from argparse import Namespace
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path
from unittest import mock

_path = Path(__file__).parents[1] / "skills/captain/scripts/crew"
_loader = SourceFileLoader("crew", str(_path))
crew = module_from_spec(spec_from_loader("crew", _loader))
_loader.exec_module(crew)

HEAD = "a" * 40
SETTINGS = {
    "worker_prefix": "shop-ticket-",
    "branch_prefix": "ticket/",
    "max_workers": 3,
    "worker_command": ["claude"],
    "workflow_paths": ["^justfile$"],
    "required_checks": ["lint", "test"],
    "caps": {
        "auth_paths": "(session|password)",
        "migrations_with_destructive_keywords": {
            "path": "^db/migrations/",
            "content": r"\b(DROP|DELETE|drop_\w+)\b",
            "ignore": r"^def downgrade\b.*?(?=^\S|\Z)",
        },
    },
}


def settings(**changes):
    return mock.patch.object(crew, "config", lambda: {**SETTINGS, **changes})


class Config(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder) / "shop"
            (root / "docs/agents").mkdir(parents=True)
            if text is not None:
                (root / crew.CONFIG_PATH).write_text(text)
            with mock.patch.object(crew, "main_checkout", lambda: root), \
                    mock.patch.object(crew, "run", lambda command: str(root)):
                return crew.config()

    def test_defaults_carry_the_project_name(self):
        loaded = self.load("{}")
        self.assertEqual(loaded["worker_prefix"], "shop-ticket-")
        self.assertEqual(loaded["branch_prefix"], "ticket/")
        self.assertEqual(loaded["max_workers"], 3)

    def test_the_project_overrides_a_default(self):
        self.assertEqual(self.load('{"branch_prefix": ""}')["branch_prefix"], "")

    def test_a_missing_file_names_the_setup_skill(self):
        with self.assertRaises(SystemExit) as stopped:
            self.load(None)
        self.assertIn("crew-setup", str(stopped.exception))

    def test_a_misspelled_key_is_refused(self):
        with self.assertRaises(SystemExit) as stopped:
            self.load('{"max_worker": 2}')
        self.assertIn("max_worker", str(stopped.exception))


class Caps(unittest.TestCase):
    def flag(self, changed, files=None):
        return crew.flag_caps(SETTINGS, changed, lambda path: (files or {}).get(path, ""))

    def test_workflow_paths_are_flagged_in_every_project(self):
        for path in ["scripts/sandbox", ".github/workflows/ci.yml", "docs/agents/delivery.md",
                     "apps/web/AGENTS.md", "CLAUDE.md", "CODING_STANDARDS.md"]:
            self.assertEqual(self.flag([path])["workflow_paths"], [path])

    def test_the_project_adds_its_own_workflow_paths(self):
        self.assertEqual(self.flag(["justfile", "src/a.ts"])["workflow_paths"], ["justfile"])

    def test_a_path_cap_ignores_case(self):
        self.assertEqual(self.flag(["src/Session.ts", "src/a.ts"])["auth_paths"], ["src/Session.ts"])

    def test_a_content_cap_reports_the_keywords_it_found(self):
        files = {"db/migrations/2.sql": "drop table a; DELETE FROM b;", "db/migrations/3.sql": "CREATE TABLE c"}
        self.assertEqual(self.flag(list(files) + ["src/drop.sql"], files)["migrations_with_destructive_keywords"],
                         [{"path": "db/migrations/2.sql", "keywords": ["DELETE", "DROP"]}])

    def test_only_upgrade_counts_as_destructive(self):
        rule = SETTINGS["caps"]["migrations_with_destructive_keywords"]
        additive = "def upgrade():\n    op.add_column('a', c)\n\ndef downgrade():\n    op.drop_column('a', 'c')\n"
        helper = "def _clear():\n    op.execute('DELETE FROM a')\n\ndef upgrade():\n    _clear()\n\ndef downgrade():\n    op.drop_table('a')\n"
        self.assertEqual(crew.content_keywords(rule, additive), [])
        self.assertEqual(crew.content_keywords(rule, helper), ["DELETE"])

    def test_required_checks_must_be_reported_as_passed(self):
        facts = {"checks": [{"name": "lint", "result": "pass"}, {"name": "test", "result": "skipped"}]}
        self.assertEqual(crew.unproven_checks(SETTINGS, facts), ["test"])


class Tickets(unittest.TestCase):
    def test_a_ticket_is_found_by_its_whole_number(self):
        listing = "worktree /w/190\nbranch refs/heads/ticket/190-x\n\nworktree /w/19\nbranch refs/heads/ticket/19-y"
        pulls = '[{"headRefName": "ticket/190-x"}, {"headRefName": "ticket/19-y"}]'

        def fake_run(command, cwd=None, check=True):
            if command[0] == "gh":
                return pulls
            return listing if "worktree" in command else "/git/19"

        with settings(), mock.patch.object(crew, "run", fake_run):
            self.assertEqual(crew.worktree(19), (Path("/w/19"), Path("/git/19")))
            self.assertEqual(crew.pull_request(19), {"headRefName": "ticket/19-y"})

    def test_only_this_projects_workers_are_counted(self):
        listed = [{"name": "shop-ticket-19"}, {"name": "other-ticket-4"}, {"name": "shop-ticket-19-notes"}]
        with settings(), mock.patch.object(crew, "runtime", lambda: "herdr"), \
                mock.patch.object(crew, "terminals", lambda: listed):
            self.assertEqual(list(crew.workers()), [19])


class Spawn(unittest.TestCase):
    def spawn(self, live, **flags):
        calls = []

        def fake_run(command, cwd=None, check=True):
            calls.append(command)
            if command[:2] == ["gh", "issue"]:
                return '{"state": "OPEN", "title": "T"}'
            return '{"address": "t1", "first_message": {"sent": true}}'

        patches = [settings(), mock.patch.object(crew, "runtime", lambda: "herdr"),
                   mock.patch.object(crew, "workers", lambda: live), mock.patch.object(crew, "hc", lambda: "hc"),
                   mock.patch.object(crew, "main_checkout", lambda: Path("/repo")),
                   mock.patch.object(crew, "run", fake_run), mock.patch.dict("os.environ", {"HC_TERMINAL_ID": "cap"})]
        with contextlib.ExitStack() as stack, contextlib.redirect_stdout(io.StringIO()):
            for patch in patches:
                stack.enter_context(patch)
            crew.spawn(Namespace(ticket=7, model=flags.get("model"), effort=flags.get("effort")))
        return calls[-1]

    def test_the_worker_runs_deliver_with_verify_under_this_manager(self):
        command = self.spawn({}, model="opus")
        self.assertEqual(command[command.index("--name") + 1], "shop-ticket-7")
        self.assertEqual(command[-4:], ["claude", "--model", "opus", "/deliver-with-verify #7 manager=cap"])

    def test_a_duplicate_is_refused(self):
        with self.assertRaises(SystemExit) as stopped:
            self.spawn({7: {"address": "t1"}})
        self.assertIn("already runs", str(stopped.exception))

    def test_a_worker_beyond_the_limit_is_refused(self):
        with self.assertRaises(SystemExit) as stopped:
            self.spawn({1: {}, 2: {}, 3: {}})
        self.assertIn("limit 3", str(stopped.exception))


class GradeFacts(unittest.TestCase):
    def ceiling(self, changed, passed, tested, ci="SUCCESS", draft=False):
        with tempfile.TemporaryDirectory() as folder:
            git_dir = Path(folder)
            (git_dir / "delivery").mkdir()
            facts = {"tested_sha": tested, "checks": [{"name": name, "result": "pass"} for name in passed]}
            (git_dir / "delivery/confidence-facts.json").write_text(json.dumps(facts))
            pr = {"number": 7, "url": "u", "headRefOid": HEAD, "isDraft": draft}

            def fake_run(command, cwd=None, check=True):
                if command[:3] == ["gh", "pr", "view"]:
                    return json.dumps({"files": [{"path": changed}],
                                       "statusCheckRollup": [{"name": "ci", "conclusion": ci}]})
                return changed if command[:2] == ["git", "diff"] else ""

            output = io.StringIO()
            with settings(), mock.patch.object(crew, "run", fake_run), \
                    mock.patch.object(crew, "pull_request", lambda number: pr), \
                    mock.patch.object(crew, "worktree", lambda number: (Path("/w"), git_dir)), \
                    mock.patch.object(crew, "workflow_version", lambda: "abc1234"), \
                    contextlib.redirect_stdout(output):
                crew.grade_facts(Namespace(ticket=7))
            report = json.loads(output.getvalue())
            self.assertEqual(report["workflow_version"], "abc1234")
            return report["ceiling"]

    def test_the_highest_grade_the_facts_allow(self):
        both = ["lint", "test"]
        self.assertEqual(self.ceiling("src/a.ts", both, HEAD), "high")
        self.assertEqual(self.ceiling("src/a.ts", ["lint"], HEAD), "none")
        self.assertEqual(self.ceiling("src/a.ts", both, None), "none")
        self.assertEqual(self.ceiling("src/a.ts", both, HEAD, ci="FAILURE"), "none")
        self.assertEqual(self.ceiling("src/a.ts", both, HEAD, draft=True), "none")
        self.assertEqual(self.ceiling("justfile", both, HEAD), "medium")
        self.assertEqual(self.ceiling("src/password.ts", both, HEAD), "medium")
        self.assertEqual(self.ceiling("src/a.ts", both, "b" * 40), "medium")


if __name__ == "__main__":
    unittest.main()

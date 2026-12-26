"""T-13990: quoted text is data to the guard's readings that look for a name, a set or a lead, and what runs stays refused."""
from test_guard import GuardCase
import test_guard_overrefusal as tgo


class QuotedText(GuardCase):
    def test_a_task_id_in_a_name_is_read_beside_quoted_text_that_names_it(self):  # T-3626
        for text in ('"T-0443 is done (see x)"', "'the T of it costs [5]'", '"plain T here"'):
            with self.subTest(text=text):
                self.assertIsNone(self.bash(f"T=T-0539; sampo task log $T {text}", cwd=self.repo))
        for cmd in ("T=risk; sampo $T off 'a T'", "T=status; eval 'T=risk'; sampo $T off"):
            with self.subTest(cmd=cmd):
                self.assertIsNotNone(self.bash(cmd, cwd=self.repo))

    def test_a_cd_word_in_dollar_quotes_leaves_pythons_run_folder_unknown(self):  # T-7995, T-8195: the $' clause had no test
        body = tgo.RunFolderForms.BODY
        self.assertIsNone(self.bash(f"cd {{repo}} && python3 - <<'EOF'\n{body}\nEOF", cwd=self.repo), "the plain name is read")
        for form in ("cd $'{repo}' && python3 -", "$'cd' {repo} && python3 -", "$'cd' {repo}/x\npython3 -", "$'\\x63d' {repo}/x\npython3 -"):
            with self.subTest(form=form):
                self.assertIsNotNone(self.bash(f"{form} <<'EOF'\n{body}\nEOF", cwd=self.repo))

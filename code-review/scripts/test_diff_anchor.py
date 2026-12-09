import hashlib
import unittest

import diff_anchor as da

# Old file lines 1-10 -> new file. Hunk 1 (old 3-6, new 3-7): context, removed,
# two added, context. Hunk 2 (old 20-22, new 21-23): context, added, context.
DIFF = """\
diff --git a/src/app.py b/src/app.py
index 111..222 100644
--- a/src/app.py
+++ b/src/app.py
@@ -3,4 +3,5 @@ def f():
 ctx3
-gone4
+new4
+new5
 ctx5
@@ -20,2 +21,3 @@ def g():
 ctx20
+new22
 ctx21
"""


class AddedLines(unittest.TestCase):
    def test_counters_across_context_removed_and_added(self):
        positions = da.added_lines(DIFF)
        # ctx3 -> (3,3); gone4 -> old 4; new4 carries old=4, new=4; new5 carries old=4, new=5
        self.assertEqual(positions[4], (4, 4))
        self.assertEqual(positions[5], (4, 5))

    def test_second_hunk_restarts_from_its_own_header(self):
        # hunk 2 starts at old 20 / new 21: ctx20 is (20,21), new22 carries old=20
        self.assertEqual(da.added_lines(DIFF)[22], (20, 22))

    def test_only_added_lines_are_mapped(self):
        self.assertEqual(sorted(da.added_lines(DIFF)), [4, 5, 22])

    def test_no_newline_marker_does_not_shift_counters(self):
        diff = "@@ -1,1 +1,2 @@\n a\n+b\n\\ No newline at end of file\n"
        self.assertEqual(da.added_lines(diff), {2: (1, 2)})


class Anchors(unittest.TestCase):
    def test_gitlab_format(self):
        self.assertEqual(
            da.gitlab_anchor("src/app.py", 4, 5),
            hashlib.sha1(b"src/app.py").hexdigest() + "_4_5",
        )

    def test_github_format(self):
        self.assertEqual(
            da.github_anchor("src/app.py", 22),
            "diff-" + hashlib.sha256(b"src/app.py").hexdigest() + "R22",
        )

    def test_link_uses_platform_page_and_strips_existing_tab(self):
        positions = da.added_lines(DIFF)
        gl = da.link("gitlab", "https://gitlab.com/g/p/-/merge_requests/7/diffs", "src/app.py", positions, 5)
        gh = da.link("github", "https://github.com/o/r/pull/7/files", "src/app.py", positions, 5)
        self.assertEqual(gl, "https://gitlab.com/g/p/-/merge_requests/7/diffs#"
                         + hashlib.sha1(b"src/app.py").hexdigest() + "_4_5")
        self.assertEqual(gh, "https://github.com/o/r/pull/7/files#diff-"
                         + hashlib.sha256(b"src/app.py").hexdigest() + "R5")


class NotAnAddedLine(unittest.TestCase):
    def test_suggests_added_lines_within_range(self):
        positions = da.added_lines(DIFF)
        # line 3 is context; 4 and 5 are adjacent, 22 is out of range
        self.assertEqual(da.nearby_added(positions, 3), [4, 5])

    def test_nothing_nearby(self):
        self.assertEqual(da.nearby_added(da.added_lines(DIFF), 100), [])


if __name__ == "__main__":
    unittest.main()

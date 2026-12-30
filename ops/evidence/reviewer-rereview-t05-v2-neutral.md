You are the independent code reviewer for OpenSourceAid task osa-t05. Read-only review: do not modify any repository files, do not run git push or post anything online.

Scope: review the C diff `87bc907..a82610c` in the local repository at G:\test\work\upstream\nanopb on branch osa/osa-t05 against upstream issue https://github.com/nanopb/nanopb/issues/1272 ("Rework pb_decode_s() calling pb_release_s() to avoid excess stack usage").

Commands to inspect the change:
  git -C G:/test/work/upstream/nanopb diff 87bc907..a82610c
  git -C G:/test/work/upstream/nanopb show a82610c --stat

Context: this is the second revision after your earlier review. The previous findings were (1) at depth zero the reused walk continued into the parent message, (2) a limited nesting budget (PB_MESSAGE_NESTING_MAX=1) left allocations unreleased, (3) tests did not detect those. Please verify by reading the code and tests that these are resolved and check for new issues in the changed functions and tests (state save/restore, depth handling, fallback release path, test assertions).

Please keep your work simple: do not write or compile new C programs; rely on reading the diff, the surrounding source in G:\test\work\upstream\nanopb\src\pb_decode.c and src/pb_common.c, and the test file tests/mem_release/mem_release.c. You may run existing test commands if needed, but it is not required.

Write your report to G:\test\opensourceaid\ops\evidence\osa-t05\review.md with: verdict (APPROVE or REQUEST_CHANGES), findings ordered by severity with file:line references, and a short note of what you verified and how. Then reply with the verdict.

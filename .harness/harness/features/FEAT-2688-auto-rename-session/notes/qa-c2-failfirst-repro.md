===== tree t36 (hooks md5 ce39d41ac441de36b8abb72d03b07219, test md5 2be38b95eada6fc6bbd78a77a443c139)
error: expect(received).toEqual(expected)
(fail) session rename (FEAT-2688) > SC-01: a successful worktree create names the session for the plan stage [1.19ms]
error: expect(received).toEqual(expected)
(fail) session rename (FEAT-2688) > SC-02: a signature with a RESUME line names the build stage, bare or wrapped, for every station [0.27ms]
error: expect(received).toEqual(expected)
(fail) session rename (FEAT-2688) > SC-02: the last trigger wins across features and over a hand-set name [0.17ms]
error: expect(received).toEqual(expected)
(fail) session rename (FEAT-2688) > SC-02: a signature renames even when a later wrapper step exits non-zero, and a quoted spaced path [0.15ms]
error: expect(received).toEqual(expected)
(fail) session rename (FEAT-2688) > SC-04: under Herdr the tab is renamed with the label as one argument [0.16ms]
error: expect(received).toEqual(expected)
(fail) session rename (FEAT-2688) > SC-04: without HERDR_ENV no herdr process starts [0.13ms]
TypeError: out is not an Object. (evaluating '"isError" in out')
(fail) session rename (FEAT-2688) > SC-04: a Herdr failure adds one line, never an error, and the session is still renamed [0.20ms]
 4 pass
 7 fail
exit=1
===== tree t453 (hooks md5 92d2586f80df90cd58591a3d43e8c2fe, test md5 2be38b95eada6fc6bbd78a77a443c139)
error: expect(received).toEqual(expected)
(fail) session rename (FEAT-2688) > SC-03: a non-create worktree subcommand or a refused create never renames [0.31ms]
error: expect(received).toEqual(expected)
(fail) session rename (FEAT-2688) > SC-02: a signature renames even when a later wrapper step exits non-zero, and a quoted spaced path [0.20ms]
 9 pass
 2 fail
exit=1
4677 |     expect(names).toEqual([]);
                         ^
error: expect(received).toEqual(expected)

- []
+ [
+   "FEAT-1: worktree create · plan",
+ ]

- Expected  - 1
+ Received  + 3

      at <anonymous> (/private/tmp/feat2688-qa-c2/t453/tests/unit/omp-hooks.test.ts:4677:19)
(fail) session rename (FEAT-2688) > SC-03: a non-create worktree subcommand or a refused create never renames [0.45ms]
4679 | 
--
4684 |     expect(names).toEqual([BUILD_LABEL]);
                         ^
error: expect(received).toEqual(expected)

- [
-   "FEAT-2688: auto rename session · build",
- ]
+ []

- Expected  - 3
+ Received  + 1

      at <anonymous> (/private/tmp/feat2688-qa-c2/t453/tests/unit/omp-hooks.test.ts:4684:19)
(fail) session rename (FEAT-2688) > SC-02: a signature renames even when a later wrapper step exits non-zero, and a quoted spaced path [0.31ms]

